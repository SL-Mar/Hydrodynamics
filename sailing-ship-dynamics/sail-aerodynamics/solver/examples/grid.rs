//! One external grid per invocation. See examples/README.md for the binary layout.
use slmar_sail::{solve_grid, Input, PressureOptions, GRID_POINTS};
use std::io::{self, Read, Write};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = std::env::args().skip(1);
    let mode: u8 = args.next().ok_or("expected mode 0, 1, 2 or 3")?.parse()?;
    if mode > 3 || args.next().is_some() {
        return Err("expected one mode 0, 1, 2 or 3".into());
    }
    const BYTES: usize = 8 * (9 + 3 * GRID_POINTS);
    let mut bytes = vec![0; BYTES];
    let mut stdin = io::stdin().lock();
    stdin.read_exact(&mut bytes)?;
    if stdin.read(&mut [0])? != 0 {
        return Err("trailing bytes after grid".into());
    }
    let mut values = bytes
        .chunks_exact(8)
        .map(|p| f64::from_le_bytes(p.try_into().unwrap()));
    let mut next = || values.next().unwrap();
    let input = Input {
        main_fraction: next(),
        genoa_fraction: next(),
        boom_deg: next(),
        clew_deg: next(),
        forward_mps: next(),
        starboard_mps: next(),
        heel_rad: next(),
        roll_rad_s: next(),
        yaw_rad_s: next(),
    };
    let points: Vec<_> = (0..GRID_POINTS).map(|_| [next(), next(), next()]).collect();
    let options = PressureOptions {
        camber_tack: mode & 1 != 0,
        rigid: [mode & 2 != 0; 2],
    };
    let result = solve_grid(input, &points, options)?;
    let mut out = io::BufWriter::new(io::stdout().lock());
    for sail in [result.main, result.genoa] {
        for value in sail
            .force_n
            .into_iter()
            .chain([sail.yaw_nm, sail.heel_nm])
            .chain(sail.centroid_m)
            .chain(sail.pressure_pa)
        {
            out.write_all(&value.to_le_bytes())?;
        }
    }
    for value in result.axis_m.into_iter().chain([result.pitch_nm]) {
        out.write_all(&value.to_le_bytes())?;
    }
    out.flush()?;
    Ok(())
}
