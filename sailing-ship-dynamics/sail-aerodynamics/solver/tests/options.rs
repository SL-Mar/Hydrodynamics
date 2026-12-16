use slmar_sail::{solve, solve_configured, solve_grid, Error, Input, PressureOptions, GRID_POINTS};

fn state() -> Input {
    Input {
        main_fraction: 1.,
        genoa_fraction: 1.,
        boom_deg: 22.,
        clew_deg: 22.,
        forward_mps: -7.,
        starboard_mps: 0.5,
        ..Input::default()
    }
}

#[test]
fn rigid_flags_are_independent_and_do_not_leak() {
    for j in 0..2 {
        let mut i = state();
        if j == 0 {
            i.genoa_fraction = 0.;
        } else {
            i.main_fraction = 0.;
        }
        let pressure = |o| {
            let result = solve_configured(i, o).unwrap();
            [result.main, result.genoa][j].pressure_pa
        };
        let mut options = PressureOptions {
            camber_tack: true,
            ..PressureOptions::default()
        };
        let base = pressure(options);
        options.rigid[1 - j] = true;
        assert_eq!(pressure(options), base);
        options.rigid[j] = true;
        let fixed = pressure(options);
        let peak = |p: [f64; 48]| p.into_iter().map(f64::abs).fold(0., f64::max);
        assert!(peak(fixed) > peak(base));
        assert!(fixed.iter().any(|v| *v < 0.));
        options.rigid[j] = false;
        assert_eq!(pressure(options), base);
    }
}

#[test]
fn signed_zero_and_motion_mirror_for_all_flags() {
    for n in 0..8 {
        let options = PressureOptions {
            camber_tack: n & 1 != 0,
            rigid: [n & 2 != 0, n & 4 != 0],
        };
        let side = |s: f64| {
            solve_configured(
                Input {
                    boom_deg: s * 0.,
                    clew_deg: s * 13.,
                    starboard_mps: s * 3.,
                    heel_rad: s * 0.12,
                    roll_rad_s: s * 0.04,
                    yaw_rad_s: s * 0.05,
                    ..state()
                },
                options,
            )
            .unwrap()
        };
        let (a, b) = (side(1.), side(-1.));
        for (x, y) in [(a.main, b.main), (a.genoa, b.genoa)] {
            for (l, r) in x.pressure_pa.into_iter().zip(y.pressure_pa) {
                assert!((l - r).abs() < 1e-8);
            }
            assert!((x.force_n[1] + y.force_n[1]).abs() < 1e-8);
            assert!((x.heel_nm + y.heel_nm).abs() < 1e-8);
            assert!((x.yaw_nm + y.yaw_nm).abs() < 1e-8);
        }
    }
    let i = state();
    assert_eq!(
        solve(i).unwrap().main.pressure_pa,
        solve_configured(i, PressureOptions::default())
            .unwrap()
            .main
            .pressure_pa
    );
}

#[test]
fn grid_validation_and_geometry_isolation() {
    let i = Input {
        genoa_fraction: 0.,
        ..state()
    };
    let run = |i, p: &[[f64; 3]]| solve_grid(i, p, PressureOptions::default());
    let mut grid = vec![[0.; 3]; GRID_POINTS];
    assert_eq!(
        run(i, &grid[..GRID_POINTS - 1]).unwrap_err(),
        Error::InvalidInput
    );
    assert_eq!(run(i, &grid).unwrap_err(), Error::InvalidInput);
    for (j, p) in grid[..17 * 25].iter_mut().enumerate() {
        *p = [(j % 25) as f64 / 12., 0., (j / 25) as f64 / 2.];
    }
    let a = run(i, &grid).unwrap().main.force_n;
    for p in &mut grid {
        p[0] *= 1.5;
    }
    assert_ne!(a, run(i, &grid).unwrap().main.force_n);
    assert_eq!(
        run(
            Input {
                main_fraction: 0.7,
                ..i
            },
            &grid
        )
        .unwrap_err(),
        Error::InvalidInput
    );
    grid[0][1] = f64::NAN;
    assert_eq!(run(i, &grid).unwrap_err(), Error::InvalidInput);
}
