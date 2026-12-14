use slmar_sail::{solve, Error, Input};
fn rig() -> Input {
    Input {
        main_fraction: 1.,
        genoa_fraction: 1.,
        boom_deg: -12.,
        clew_deg: -12.,
        forward_mps: -7.,
        starboard_mps: -4.,
        ..Input::default()
    }
}
#[test]
fn rejects_bad_inputs() {
    for x in [
        Input {
            main_fraction: -0.01,
            ..rig()
        },
        Input {
            genoa_fraction: 1.0000001,
            ..rig()
        },
        Input {
            roll_rad_s: f64::NAN,
            ..rig()
        },
        Input {
            forward_mps: f64::INFINITY,
            ..rig()
        },
    ] {
        assert_eq!(solve(x).unwrap_err(), Error::InvalidInput);
    }
}
#[test]
fn zero_for_calm_and_bare_rig() {
    for i in [
        Input {
            main_fraction: 0.,
            genoa_fraction: 0.,
            ..rig()
        },
        Input {
            forward_mps: 0.,
            starboard_mps: 0.,
            ..rig()
        },
    ] {
        let r = solve(i).unwrap();
        assert_eq!(r.hull_force_n(), [0.; 3]);
        assert_eq!(r.main.pressure_pa, [0.; 48]);
        assert_eq!(r.genoa.pressure_pa, [0.; 48]);
        assert_eq!(r.pitch_nm, 0.);
    }
}
#[test]
fn main_and_genoa_interact_and_repeat() {
    let p = solve(rig()).unwrap();
    let q = solve(Input {
        clew_deg: -22.,
        ..rig()
    })
    .unwrap();
    assert_ne!(p.main.pressure_pa, q.main.pressure_pa);
    assert_eq!(p.main.pressure_pa, solve(rig()).unwrap().main.pressure_pa);
    assert_eq!(
        p.main.pressure_pa,
        std::thread::spawn(|| solve(rig()).unwrap().main.pressure_pa)
            .join()
            .unwrap()
    );
}
#[test]
fn port_and_starboard_mirror() {
    let a = solve(rig()).unwrap();
    let b = solve(Input {
        boom_deg: 12.,
        clew_deg: 12.,
        starboard_mps: 4.,
        ..rig()
    })
    .unwrap();
    let [x, y, z] = a.hull_force_n();
    let [u, v, w] = b.hull_force_n();
    assert!((x - u).abs() + (y + v).abs() + (z - w).abs() < 1e-8);
    for (p, q) in [(a.main, b.main), (a.genoa, b.genoa)] {
        for (l, r) in p.pressure_pa.iter().zip(q.pressure_pa) {
            assert!((l - r).abs() < 1e-8);
        }
        assert!((p.heel_nm + q.heel_nm).abs() < 1e-8);
        assert!((p.yaw_nm + q.yaw_nm).abs() < 1e-8);
    }
}
#[test]
fn force_scales_with_speed_squared() {
    let a = solve(rig()).unwrap();
    let b = solve(Input {
        forward_mps: -14.,
        starboard_mps: -8.,
        ..rig()
    })
    .unwrap();
    for (p, q) in a.hull_force_n().iter().zip(b.hull_force_n()) {
        assert!((4. * p - q).abs() < 1e-8);
    }
}
#[test]
fn inverse_heel_rotation() {
    let a = solve(Input {
        heel_rad: 0.31,
        ..rig()
    })
    .unwrap();
    let [x, y, z] = a.hull_force_n();
    let (s, c) = 0.31_f64.sin_cos();
    for (l, r) in [x, c * y + s * z, c * z - s * y]
        .into_iter()
        .zip(a.level_force_n())
    {
        assert!((l - r).abs() < 1e-8);
    }
}
#[test]
fn all_headings_finite() {
    for angle in (0..=360).step_by(10) {
        let (s, c) = (angle as f64).to_radians().sin_cos();
        for boom in [5., 15., 28., 45., 65., 84.] {
            let i = Input {
                boom_deg: boom,
                clew_deg: 12.,
                forward_mps: -10. * c,
                starboard_mps: 10. * s,
                ..rig()
            };
            assert!(solve(i)
                .unwrap()
                .hull_force_n()
                .iter()
                .all(|v| v.is_finite()));
        }
    }
}
