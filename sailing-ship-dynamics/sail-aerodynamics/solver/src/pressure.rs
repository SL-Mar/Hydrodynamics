//! SLMar demo pressure kernel with synthetic geometry, SI. Independent implementation of the vortex-ring
//! method. References and limits are in SOURCES.md. Axes aft, starboard, up.
//! A geometry cache contains linear responses only, never the state of a boat.
use std::cell::RefCell;
use std::f64::consts::PI;
use std::ops::{Add, Mul, Sub};
const C: usize = 6;
const H: usize = 8;
const S: usize = C * H;
const RHO: f64 = 1.225;
const OUT: usize = 8 + S;
const RAD: f64 = PI / 180.;
#[derive(Clone, Copy, Debug, Default)]
struct V(f64, f64, f64);
impl Add for V {
    type Output = Self;
    fn add(self, b: V) -> V {
        V(self.0 + b.0, self.1 + b.1, self.2 + b.2)
    }
}
impl Sub for V {
    type Output = Self;
    fn sub(self, b: V) -> V {
        V(self.0 - b.0, self.1 - b.1, self.2 - b.2)
    }
}
impl Mul<f64> for V {
    type Output = Self;
    fn mul(self, k: f64) -> V {
        V(self.0 * k, self.1 * k, self.2 * k)
    }
}
impl V {
    fn dot(self, b: V) -> f64 {
        self.0 * b.0 + self.1 * b.1 + self.2 * b.2
    }
    fn cross(self, b: V) -> V {
        V(
            self.1 * b.2 - self.2 * b.1,
            self.2 * b.0 - self.0 * b.2,
            self.0 * b.1 - self.1 * b.0,
        )
    }
    fn len(self) -> f64 {
        self.dot(self).sqrt()
    }
    fn heel(self, s: f64, c: f64) -> V {
        V(self.0, c * self.1 + s * self.2, c * self.2 - s * self.1)
    }
}
#[derive(Clone, Copy)]
struct Surface<'a> {
    grid: Option<&'a [[f64; 3]]>,
    rig: Option<[f64; 6]>,
    jib: bool,
    fraction: f64,
    angle: f64,
}
impl Surface<'_> {
    // Fictional test rig with a three metre foretriangle base.
    fn point(self, h: f64, t: f64) -> V {
        if let Some(grid) = self.grid {
            // Callers sample half rows and quarter chords, including both endpoints.
            let row = (h / 0.999 * (2 * H) as f64).round() as usize;
            let col = (t * (4 * C) as f64).round() as usize;
            let index = (usize::from(self.jib) * (2 * H + 1) + row) * (4 * C + 1) + col;
            let [x, y, z] = grid[index];
            return V(x, y, z);
        }
        let a = self.angle;
        let d = self.fraction;
        let (sn, cs) = a.sin_cos();
        let chord = if let Some([_, main, jib, ..]) = self.rig {
            if self.jib {
                jib * (1. - h)
            } else {
                main * (1. - h) * (1. + 0.4 * h)
            }
        } else if self.jib {
            4.00 * (1. - h)
        } else {
            3.50 * (1. - h) * (1. + 0.4 * h)
        };
        let camber = if self.rig.is_some() {
            if self.jib {
                0.08
            } else {
                0.06
            }
        } else if self.jib {
            0.08
        } else {
            0.06
        };
        let y = a.signum() * camber * (PI * t).sin() * (1.12 - 0.25 * t) * chord;
        if let Some([span, _, _, run, rise, _]) = self.rig {
            if !self.jib {
                let x = chord * t;
                return V(
                    -0.5 + x * cs - y * sn,
                    x * sn + y * cs,
                    2.0 + d * (span * h + 0.05 * t * (1. - h)),
                );
            }
            let (st, ct) = run.atan2(rise).sin_cos();
            let x = chord * t * ct;
            let z = run.hypot(rise) * h + chord * t * st + 0.15 * t * (1. - h);
            let aft = d * (x * cs - y * sn);
            return V(
                -0.5 - run + aft * ct + z * st,
                d * (x * sn + y * cs),
                1.0 + z * ct - aft * st,
            );
        }
        if self.jib {
            let (st, ct) = 3.0_f64.atan2(10.0).sin_cos();
            let x = chord * t * ct;
            let z = 10.44030650891055 * h + chord * t * st + 0.15 * t * (1. - h);
            let aft = d * (x * cs - y * sn);
            V(
                -3.5 + aft * ct + z * st,
                d * (x * sn + y * cs),
                1.0 + z * ct - aft * st,
            )
        } else {
            let x = chord * t;
            V(
                -0.5 + x * cs - y * sn,
                x * sn + y * cs,
                2.0 + d * (10.00 * h + 0.05 * t * (1. - h)),
            )
        }
    }
}
#[derive(Clone)]
struct Cell {
    sail: usize,
    local: usize,
    center: V,
    normal: V,
    area: f64,
    collocation: V,
    ring: [V; 4],
    response: [f64; 5],
    solo: [f64; 5],
    incidence: f64,
}
// Finite segment Biot-Savart law with a small regularising core at the wake.
fn segment(p: V, a: V, b: V, core: f64) -> V {
    let r = p - a;
    let t = p - b;
    let d = b - a;
    let v = r.cross(t);
    let z = v.dot(v) + core * core * d.dot(d);
    if z < 1e-22 {
        return V::default();
    }
    v * ((d.dot(r) / r.len().max(1e-10) - d.dot(t) / t.len().max(1e-10)) / (4. * PI * z))
}
fn field(p: V, ring: [V; 4], core: f64) -> V {
    let [a, b, c, d] = ring;
    segment(p, a, b, core)
        + segment(p, b, c, core)
        + segment(p, c, d, core)
        + segment(p, d, a, core)
}

/// Optional treatment of twisted and prescribed shapes. Both flags default to off.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct PressureOptions {
    /// Use span-integrated camber for set side and area-average the coupling.
    pub camber_tack: bool,
    /// Prescribed shapes cannot luff. Order is main, genoa.
    pub rigid: [bool; 2],
}

impl Surface<'_> {
    fn set_side(self) -> f64 {
        // The chord of a twisted sail can cross the centreline. The signed
        // area between the chord and midchord still identifies the camber.
        let mut volume = 0.;
        let dh = 0.999 / H as f64;
        for row in 0..H {
            let h = (row as f64 + 0.5) * dh;
            let luff = self.point(h, 0.);
            let chord = self.point(h, 1.) - luff;
            let mid = self.point(h, 0.5) - luff;
            let span = self.point((row + 1) as f64 * dh, 0.) - self.point(row as f64 * dh, 0.);
            volume += chord.cross(mid).2 * span.len();
        }
        if volume == 0. {
            self.angle.signum()
        } else {
            volume.signum()
        }
    }
}

/// Number of three-component samples for two externally supplied sail surfaces.
pub const GRID_POINTS: usize = 2 * (2 * H + 1) * (4 * C + 1);

struct Lattice {
    cells: Vec<Cell>,
    sides: [f64; 2],
}

fn panels(
    g: [f64; 4],
    rig: Option<[f64; 6]>,
    grid: Option<&[[f64; 3]]>,
    camber_tack: bool,
) -> Result<Lattice, i32> {
    let mut sides = [0.; 2];
    let mut cells = Vec::new();
    for sail in 0..2 {
        if g[sail] <= 0.001 {
            continue;
        }
        let surf = Surface {
            grid,
            rig,
            jib: sail == 1,
            fraction: g[sail],
            angle: g[sail + 2] * RAD,
        };
        // Fixed wake leaves each leech 11 degrees off the chord. Geometry is frozen
        // during the steady solve. The downstream closure is 1,400 m away.
        sides[sail] = if camber_tack {
            surf.set_side()
        } else {
            surf.angle.signum()
        };
        let theta = surf.angle + sides[sail] * 11. * RAD;
        let wake = V(theta.cos(), theta.sin(), 0.) * 1400.;
        for i in 0..H {
            let p = |j: f64, t: f64| surf.point((i as f64 + j) / H as f64 * 0.999, t / C as f64);
            for k in 0..C {
                let t = k as f64;
                let (a, b, c, d) = (p(0., t), p(1., t), p(1., t + 1.), p(0., t + 1.));
                let av = (c - a).cross(b - d) * (-0.5);
                let area = av.len();
                if grid.is_some() && (!area.is_finite() || area <= 0.) {
                    return Err(-2);
                }
                let normal = av * (1. / area);
                let x = p(0., t + 0.25);
                let y = p(1., t + 0.25);
                let (z, w) = if k + 1 == C {
                    (y + wake, x + wake)
                } else {
                    (p(1., t + 1.25), p(0., t + 1.25))
                };
                let collocation = (p(0., t + 0.75) + p(1., t + 0.75)) * 0.5;
                let chord = p(0.5, C as f64) - p(0.5, 0.);
                if grid.is_some() && (!chord.0.hypot(chord.1).is_normal()) {
                    return Err(-2);
                }
                cells.push(Cell {
                    sail,
                    local: i * C + k,
                    center: (a + b + c + d) * 0.25,
                    area,
                    normal,
                    collocation,
                    ring: [x, y, z, w],
                    response: [0.; 5],
                    solo: [0.; 5],
                    incidence: chord.1.atan2(chord.0),
                });
            }
        }
    }
    Ok(Lattice { cells, sides })
}
fn incident(p: V, u: [f64; 5]) -> V {
    V(
        u[0] + u[4] * p.1,
        u[1] - u[3] * p.2 + u[4] * p.0,
        u[2] + u[3] * p.1,
    )
}
fn solve(cells: &mut [Cell]) -> bool {
    let n = cells.len();
    let stride = n + 5;
    let mut mat = vec![0.; n * stride];
    for (i, p) in cells.iter().enumerate() {
        let row = &mut mat[i * stride..(i + 1) * stride];
        for (j, q) in cells.iter().enumerate() {
            row[j] = p.normal.dot(field(
                p.collocation,
                q.ring,
                if p.sail == q.sail { 0.005 } else { 0.28 },
            ))
        }
        for j in 0..5 {
            let mut unit = [0.; 5];
            unit[j] = 1.;
            row[n + j] = -p.normal.dot(incident(p.collocation, unit));
        }
    }
    // Partial pivoting. Five RHS allow fast, exact updates for changing velocity.
    for k in 0..n {
        let mut pivot = k;
        for i in k + 1..n {
            if mat[i * stride + k].abs() > mat[pivot * stride + k].abs() {
                pivot = i
            }
        }
        let den = mat[pivot * stride + k];
        if !den.is_finite() || den.abs() < 1e-10 {
            return false;
        }
        for j in k..stride {
            mat.swap(k * stride + j, pivot * stride + j)
        }
        let (head, tail) = mat.split_at_mut((k + 1) * stride);
        let top = &head[k * stride..];
        for row in tail.chunks_exact_mut(stride) {
            let s = row[k] / den;
            for (v, w) in row[k..].iter_mut().zip(&top[k..]) {
                *v -= s * w
            }
        }
    }
    for k in (0..n).rev() {
        let row = &mat[k * stride..(k + 1) * stride];
        for j in 0..5 {
            let mut r = row[n + j];
            for i in k + 1..n {
                r -= row[i] * cells[i].response[j]
            }
            cells[k].response[j] = r / row[k];
        }
    }
    true
}
fn smooth(x: f64) -> f64 {
    let t = x.clamp(0., 1.);
    t * t * (3. - 2. * t)
}
fn gamma(p: &Cell, flow: [f64; 5]) -> f64 {
    p.response.iter().zip(flow).map(|(x, y)| x * y).sum()
}
// Use mean rig-plane wind to classify separation. Roll impulses belong
// to the circulation solve. Legacy flexible operation keeps its arithmetic.
fn activity(p: &Cell, wind: f64, side: f64, options: PressureOptions) -> (f64, f64) {
    let rel = side * wind;
    let rigid = options.rigid[p.sail];
    let alpha = if options.camber_tack || rigid {
        let delta = wind - p.incidence;
        side * delta.sin().atan2(delta.cos())
    } else {
        rel - p.incidence.abs()
    };
    let (fill, separation_angle) = if rigid {
        // Reversed incidence can carry a signed load on a fixed shape.
        (1., alpha.abs())
    } else {
        (
            smooth((alpha / RAD + 1.) / 11.) * smooth(rel / RAD / 12.),
            alpha,
        )
    };
    let attached = fill * (1. - smooth((separation_angle / RAD - 16.) / 27.));
    (fill, attached)
}

fn coupling_weights(
    cells: &[Cell],
    wind: f64,
    sides: [f64; 2],
    options: PressureOptions,
) -> [f64; 2] {
    let mut coupling = [0.; 2];
    for sail in cells.chunks(S) {
        let p = &sail[0];
        let i = p.sail;
        coupling[i] = if options.camber_tack {
            // A single row cannot represent the whole twisted sail.
            let mut active = 0.;
            let mut area = 0.;
            for cell in sail {
                active += cell.area * activity(cell, wind, sides[i], options).1;
                area += cell.area;
            }
            active / area
        } else if options.rigid[i] {
            activity(p, wind, p.incidence.signum(), options).1
        } else {
            let rel = p.incidence.signum() * wind / RAD;
            let alpha = rel - p.incidence.abs() / RAD;
            smooth((alpha + 1.) / 11.) * smooth(rel / 12.) * (1. - smooth((alpha - 16.) / 27.))
        };
    }
    coupling
}

fn evaluate(
    lattice: &Lattice,
    flow: [f64; 5],
    heel: f64,
    out: &mut [f64],
    rho: f64,
    options: PressureOptions,
) {
    let cells = &lattice.cells;
    let sides = lattice.sides;
    let (s, c) = heel.sin_cos();
    let mut weight = [0.; 2];
    let mut pitch = 0.;
    let wind = flow[1].atan2(flow[0]);
    let coupling = coupling_weights(cells, wind, sides, options);
    let mut prev = 0.;
    out.fill(0.);
    for p in cells {
        let u = incident(p.center, flow);
        let solo: f64 = p.solo.iter().zip(flow).map(|(x, y)| x * y).sum();
        let a = solo + coupling[1 - p.sail] * (gamma(p, flow) - solo);
        let delta = if p.local % C == 0 { a } else { a - prev };
        prev = a;
        let line = p.ring[1] - p.ring[0];
        let q = 0.5 * rho * u.dot(u);
        let raw = rho * delta * u.cross(line).dot(p.normal) / p.area;
        let side = if options.camber_tack {
            sides[p.sail]
        } else {
            p.incidence.signum()
        };
        let (fill, attached) = activity(p, wind, side, options);
        let vn = p.normal.dot(u);
        let bluff = 0.5 * rho * 1.25 * vn * vn.abs();
        let pressure =
            attached * raw.clamp(-4. * q, 4. * q) + (1. - attached) * bluff * (0.08 + 0.92 * fill);
        let f = p.normal * (pressure * p.area);
        let r = p.center.heel(s, c);
        let w = f.heel(s, c);
        let v = &mut out[p.sail * OUT..(p.sail + 1) * OUT];
        v[0] -= w.0;
        v[1] += w.1;
        v[2] += w.2;
        v[3] += r.1 * w.0 - r.0 * w.1;
        pitch += r.0 * w.2 - r.2 * w.0;
        v[4] += r.2 * w.1 - r.1 * w.2;
        let m = f.len();
        weight[p.sail] += m;
        v[5] -= r.0 * m;
        v[6] += r.1 * m;
        v[7] += r.2 * m;
        // Positive delta-p is towards the set of the sail on either tack.
        v[8 + p.local] = pressure * side;
    }
    // Store the point on the resultant central axis closest to the load
    // centroid. Moments, including the remaining free couple, are not discarded.
    let f = V(
        out[0] + out[OUT],
        out[1] + out[OUT + 1],
        out[2] + out[OUT + 2],
    );
    let moment = V(-out[4] - out[OUT + 4], pitch, out[3] + out[OUT + 3]);
    let mut centre = V::default();
    if weight[0] + weight[1] > 0. {
        centre = V(
            out[5] + out[OUT + 5],
            out[6] + out[OUT + 6],
            out[7] + out[OUT + 7],
        ) * (1. / (weight[0] + weight[1]));
    }
    if f.len() > 1. {
        centre = centre + f.cross(moment - centre.cross(f)) * (1. / f.dot(f));
    }
    out[OUT * 2..].copy_from_slice(&[centre.0, centre.1, centre.2, pitch]);
    for (v, m) in out.chunks_exact_mut(OUT).zip(weight) {
        if m > 0. {
            for x in &mut v[5..8] {
                *x /= m
            }
        }
    }
}
fn prepare(mut lattice: Lattice) -> Result<Lattice, i32> {
    for part in lattice.cells.chunks_mut(S) {
        if !solve(part) {
            return Err(-3);
        }
        for cell in part {
            cell.solo = cell.response
        }
    }
    if lattice.cells.len() > S && !solve(&mut lattice.cells) {
        return Err(-3);
    }
    Ok(lattice)
}

// Only the tack option changes geometry. Rigidity is evaluated for every flow.
struct Cached {
    key: [u64; 4],
    rig: Option<[f64; 6]>,
    camber_tack: bool,
    lattice: Lattice,
}
type Cache = std::collections::VecDeque<Cached>;
thread_local! { static CACHE: RefCell<Cache> = const { RefCell::new(Cache::new()) }; }
/// Input fractions, signed main and genoa angles in degrees, apparent flow
/// (forward, starboard), heel, roll rate, yaw rate. Output SI per sail:
/// forward, starboard, up, yaw, heel, load centroid XYZ, 8x6 delta-p. Final four entries: combined central axis XYZ and pitch.
/// Safety: callers provide separate valid arrays of the stated lengths.
#[no_mangle]
pub unsafe extern "C" fn slmar_v1(input: *const f64, n: usize, output: *mut f64, m: usize) -> i32 {
    run(input, n, output, m, None)
}

/// Evaluate one parameterised two-sail case. See ABI.md for the geometry convention.
///
/// # Safety
/// Supply separate valid arrays of 6, 9 and 116 doubles respectively.
#[no_mangle]
pub unsafe extern "C" fn slmar_rig_v2(
    rig: *const f64,
    count: usize,
    input: *const f64,
    n: usize,
    output: *mut f64,
    m: usize,
) -> i32 {
    if rig.is_null() || count != 6 {
        return -1;
    }
    let mut geometry = [0.; 6];
    geometry.copy_from_slice(std::slice::from_raw_parts(rig, count));
    if geometry.iter().any(|v| !v.is_finite() || *v <= 0.) {
        return -2;
    }
    run(input, n, output, m, Some(geometry))
}

unsafe fn run(
    input: *const f64,
    n: usize,
    output: *mut f64,
    m: usize,
    rig: Option<[f64; 6]>,
) -> i32 {
    if input.is_null() || output.is_null() || n != 9 || m != OUT * 2 + 4 {
        return -1;
    }
    let a = std::slice::from_raw_parts(input, n);
    let out = std::slice::from_raw_parts_mut(output, m);
    configured(a, out, rig, None, PressureOptions::default())
}

pub(crate) fn configured(
    a: &[f64],
    out: &mut [f64],
    rig: Option<[f64; 6]>,
    grid: Option<&[[f64; 3]]>,
    options: PressureOptions,
) -> i32 {
    if a.len() != 9 || out.len() != OUT * 2 + 4 {
        return -1;
    }
    if a.iter().any(|x| !x.is_finite()) || a[0].min(a[1]) < 0. || a[0].max(a[1]) > 1.000001 {
        return -2;
    }
    let g = [a[0], a[1], a[2], a[3]];
    let flow = [-a[4], a[5] * a[6].cos(), a[5] * a[6].sin(), a[7], a[8]];
    let build = || panels(g, rig, grid, options.camber_tack).and_then(prepare);
    let mut apply = |lattice: &Lattice| {
        evaluate(lattice, flow, a[6], out, rig.map_or(RHO, |r| r[5]), options);
        if out.iter().all(|v| v.is_finite()) {
            0
        } else {
            -4
        }
    };
    if let Some(points) = grid {
        if points.len() != GRID_POINTS
            || points.iter().flatten().any(|x| !x.is_finite())
            || a[..2].iter().any(|&v| v != 0. && v != 1.)
        {
            return -2;
        }
        // External shapes may differ even at identical angles. Never cache these.
        return match build() {
            Ok(lattice) => apply(&lattice),
            Err(code) => code,
        };
    }
    let key = g.map(f64::to_bits);
    CACHE.with(|store| {
        let mut cache = store.borrow_mut();
        let hit = cache
            .iter()
            .position(|p| p.rig == rig && p.camber_tack == options.camber_tack && p.key == key);
        if let Some(i) = hit {
            cache.swap(0, i)
        } else {
            let lattice = match build() {
                Ok(lattice) => lattice,
                Err(code) => return code,
            };
            if cache.len() >= 256 {
                cache.pop_back();
            }
            cache.push_front(Cached {
                key,
                rig,
                camber_tack: options.camber_tack,
                lattice,
            });
        }
        apply(&cache[0].lattice)
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn twisted_grid_uses_camber_for_wake_and_weights_by_area() {
        // The chord starts on the positive side and crosses zero higher up.
        // Camber stays negative. Vary chord width to exercise area weighting.
        let mut points = vec![[0.; 3]; GRID_POINTS];
        for row in 0..=2 * H {
            let h = row as f64 / (2 * H) as f64;
            for col in 0..=4 * C {
                let t = col as f64 / (4 * C) as f64;
                let x = t * (2. - h);
                points[row * (4 * C + 1) + col] =
                    [x, x * (0.2 - 0.8 * h) - 0.25 * t * (1. - t), 5. * h];
            }
        }
        let g = [1., 0., 10., 0.];
        let legacy = panels(g, None, Some(&points), false).unwrap();
        let fixed = panels(g, None, Some(&points), true).unwrap();
        assert_eq!(legacy.sides[0], 1.);
        assert_eq!(fixed.sides[0], -1.);
        for (lat, theta) in [(&legacy, 21.), (&fixed, -1.)] {
            for leech in lat.cells.chunks_exact(C).map(|row| &row[C - 1]) {
                let wake = leech.ring[2] - leech.ring[1];
                assert!((wake.1.atan2(wake.0) / RAD - theta).abs() < 1e-12);
            }
        }
        let opt = PressureOptions {
            camber_tack: true,
            rigid: [false; 2],
        };
        let wind = -14. * RAD;
        let weight = coupling_weights(&fixed.cells, wind, fixed.sides, opt)[0];
        let mut total = 0.;
        let mut sum = 0.;
        for p in &fixed.cells {
            // All angles for this geometry are inside the principal interval.
            let alpha = (p.incidence - wind) / RAD;
            let attached = smooth((alpha + 1.) / 11.) * (1. - smooth((alpha - 16.) / 27.));
            total += p.area;
            sum += p.area * attached;
        }
        assert!(weight > 0. && weight < 1.);
        assert!((sum / total - weight).abs() < 1e-14);
    }

    #[test]
    fn sampled_demo_round_trip_all_modes() {
        let a = [1., 1., -10., -16., -8., -3., -0.2, 0.03, 0.07];
        let mut grid = Vec::new();
        for j in 0..2 {
            let sail = Surface {
                grid: None,
                rig: None,
                jib: j == 1,
                fraction: 1.,
                angle: a[j + 2] * RAD,
            };
            for r in 0..=2 * H {
                for c in 0..=4 * C {
                    let p =
                        sail.point(r as f64 / (2 * H) as f64 * 0.999, c as f64 / (4 * C) as f64);
                    grid.push([p.0, p.1, p.2]);
                }
            }
        }
        for mode in [0, 1, 2, 3, 4, 5, 6, 7, 0] {
            let options = PressureOptions {
                camber_tack: mode & 1 != 0,
                rigid: [mode & 2 != 0, mode & 4 != 0],
            };
            let mut demo = [0.; 116];
            let mut sampled = [0.; 116];
            assert_eq!(configured(&a, &mut demo, None, None, options), 0);
            assert_eq!(configured(&a, &mut sampled, None, Some(&grid), options), 0);
            for (x, y) in demo.into_iter().zip(sampled) {
                assert!((x - y).abs() < 1e-8);
            }
        }
    }
}
