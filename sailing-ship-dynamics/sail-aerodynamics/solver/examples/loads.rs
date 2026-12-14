//! Emit two 8 by 6 pressure grids in Pa and the hull-frame resultant in N.
use slmar_sail::{solve, Input};
fn main() -> Result<(), slmar_sail::Error> {
    let state = Input {
        main_fraction: 1.,
        genoa_fraction: 1.,
        boom_deg: -12.,
        clew_deg: -12.,
        forward_mps: -7.,
        starboard_mps: -4.,
        ..Input::default()
    };
    let loads = solve(state)?;
    println!("Forward, starboard, up (N)   {:.3?}", loads.hull_force_n());
    for (name, sail) in [("Main", loads.main), ("Genoa", loads.genoa)] {
        println!("{name} pressure difference (Pa), head first");
        for row in sail.pressure_pa.chunks_exact(6).rev() {
            for value in row {
                print!("{value:9.2}")
            }
            println!();
        }
    }
    Ok(())
}
