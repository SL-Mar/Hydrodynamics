//! Coupled mainsail and genoa loads from a fictional demonstration rig.
//!
//! [Input] takes **air velocity relative to the boat**, pointing downwind.
//! [solve] returns a pressure grid and integrated loads for each sail.
//! Use [Solution::hull_force_n] for a frame that heels with the deck.
//!
//! ```
//! use slmar_sail::{Input, solve};
//! let state = Input {
//!     main_fraction: 1.0, genoa_fraction: 1.0,
//!     boom_deg: -12.0, clew_deg: -12.0,
//!     forward_mps: -7.0, starboard_mps: -4.0,
//!     heel_rad: 0.0, roll_rad_s: 0.0, yaw_rad_s: 0.0,
//! };
//! let loads = solve(state).unwrap();
//! let [drive, side, up] = loads.hull_force_n();
//! assert!((drive - 436.3584).abs() < 0.001);
//! assert!(side < 0.0 && up > 0.0);
//! assert_eq!(loads.main.pressure_pa.len(), 48);
//! ```
//!
//! See [model] for equations and limits and [abi] for the C interface.

mod pressure;
pub use pressure::{PressureOptions, GRID_POINTS};

/// One instantaneous rig state. All fields must be finite.
#[derive(Clone, Copy, Debug, Default)]
pub struct Input {
    /// Exposed mainsail fraction, 0 to 1.
    pub main_fraction: f64,
    /// Exposed genoa fraction, 0 to 1.
    pub genoa_fraction: f64,
    /// Actual boom rotation from aft, positive to starboard, in degrees.
    pub boom_deg: f64,
    /// Actual genoa rotation from aft, positive to starboard, in degrees.
    pub clew_deg: f64,
    /// Air velocity along the heading, positive forward, m/s.
    pub forward_mps: f64,
    /// Air velocity across the level boat frame, positive to starboard, m/s.
    pub starboard_mps: f64,
    /// Heel angle in radians. Positive lowers the starboard rail.
    pub heel_rad: f64,
    /// Rate of change of heel, rad/s.
    pub roll_rad_s: f64,
    /// Heading rate, positive turning to starboard, rad/s.
    pub yaw_rad_s: f64,
}

/// Loads in the level frame aligned with heading.
#[derive(Clone, Debug)]
pub struct Sail {
    /// Forward, starboard and up components in N.
    pub force_n: [f64; 3],
    /// Yaw moment in N m, positive to starboard.
    pub yaw_nm: f64,
    /// Heeling moment in N m, positive starboard rail down.
    pub heel_nm: f64,
    /// Force-magnitude-weighted position in m. Zero when unloaded.
    pub centroid_m: [f64; 3],
    /// Signed pressure difference in Pa. Index = 6 * height row + chord column.
    /// Row 0 starts at the foot, column 0 at the luff.
    pub pressure_pa: [f64; 48],
}
impl Sail {
    fn parse(v: &[f64; 116], k: usize) -> Self {
        Self {
            force_n: std::array::from_fn(|i| v[k + i]),
            yaw_nm: v[k + 3],
            heel_nm: v[k + 4],
            centroid_m: std::array::from_fn(|i| v[k + 5 + i]),
            pressure_pa: std::array::from_fn(|i| v[k + 8 + i]),
        }
    }
}

/// Joint solution for both sails.
#[derive(Clone, Debug)]
pub struct Solution {
    /// Mainsail loads.
    pub main: Sail,
    /// Genoa loads.
    pub genoa: Sail,
    /// Point on the resultant central axis in m, in level axes.
    /// At or below 1 N the kernel uses the load centroid instead.
    pub axis_m: [f64; 3],
    /// Combined pitch component in N m, using the convention in [abi].
    pub pitch_nm: f64,
    heel: f64,
}
impl Solution {
    /// Sum of both sail forces in heading-aligned level axes, N.
    pub fn level_force_n(&self) -> [f64; 3] {
        std::array::from_fn(|i| self.main.force_n[i] + self.genoa.force_n[i])
    }
    /// Total sail force in N along forward, starboard and up axes attached to the heeled hull.
    pub fn hull_force_n(&self) -> [f64; 3] {
        let [x, y, z] = self.level_force_n();
        let (s, c) = self.heel.sin_cos();
        [x, c * y - s * z, s * y + c * z]
    }
}
/// Solver error. Discard the result and check the input state.
#[derive(Debug, Clone, Copy, Eq, PartialEq)]
pub enum Error {
    /// Invalid state, fraction, external grid length or panel geometry.
    InvalidInput,
    /// Linear solve encountered a singular or nonfinite pivot.
    Singular,
    /// Nonfinite numerical output.
    NonFinite,
    /// Internal ABI mismatch.
    Interface,
}
impl std::fmt::Display for Error {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(match self {
            Self::InvalidInput => "invalid rig input",
            Self::Singular => "singular influence matrix",
            Self::NonFinite => "nonfinite load result",
            Self::Interface => "kernel interface mismatch",
        })
    }
}
impl std::error::Error for Error {}

/// Evaluate the coupled sails at one instant without advancing a simulation clock.
///
/// # Errors
/// Returns [Error] for invalid input or a numerical failure.
pub fn solve(i: Input) -> Result<Solution, Error> {
    solve_configured(i, PressureOptions::default())
}

/// Solve the synthetic rig with explicit tack, coupling and rigidity settings.
///
/// # Errors
/// Returns [Error] for invalid input or a numerical failure.
pub fn solve_configured(i: Input, options: PressureOptions) -> Result<Solution, Error> {
    evaluate(i, options, None)
}

/// Use caller-sampled surfaces with the same 8 × 6 panels per sail.
///
/// Supply [GRID_POINTS] triples in metres, ordered main then genoa, row then column.
/// Each surface has 17 foot-to-head rows and 25 luff-to-leech columns.
/// Coordinates are aft, starboard, up in the unheeled rig frame. Sample at
/// h = 0.999 * row / 16 and t = column / 24. Angles set the wake reference.
/// Supply the already shaped surfaces. Fractions select absent (0) or present (1).
/// Geometry is borrowed only for this call and bypasses the demo cache.
///
/// # Errors
/// Returns [Error] for invalid input, degenerate panels or a numerical failure.
pub fn solve_grid(
    i: Input,
    points: &[[f64; 3]],
    options: PressureOptions,
) -> Result<Solution, Error> {
    evaluate(i, options, Some(points))
}

fn evaluate(
    i: Input,
    options: PressureOptions,
    grid: Option<&[[f64; 3]]>,
) -> Result<Solution, Error> {
    if ![i.main_fraction, i.genoa_fraction]
        .iter()
        .all(|v| (0.0..=1.0).contains(v))
    {
        return Err(Error::InvalidInput);
    }
    let a = [
        i.main_fraction,
        i.genoa_fraction,
        i.boom_deg,
        i.clew_deg,
        i.forward_mps,
        i.starboard_mps,
        i.heel_rad,
        i.roll_rad_s,
        i.yaw_rad_s,
    ];
    let mut v = [0.; 116];
    let code = pressure::configured(&a, &mut v, None, grid, options);
    match code {
        0 => Ok(Solution {
            main: Sail::parse(&v, 0),
            genoa: Sail::parse(&v, 56),
            axis_m: [v[112], v[113], v[114]],
            pitch_nm: v[115],
            heel: i.heel_rad,
        }),
        -2 => Err(Error::InvalidInput),
        -3 => Err(Error::Singular),
        -4 => Err(Error::NonFinite),
        _ => Err(Error::Interface),
    }
}

#[doc=include_str!("../MODEL.md")]
pub mod model {}
#[doc=include_str!("../ABI.md")]
pub mod abi {}
