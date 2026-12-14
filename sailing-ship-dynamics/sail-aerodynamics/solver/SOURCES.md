# Credits and provenance

SL-Mar developed the Rust pressure kernel independently. These projects supplied methods, ideas and comparison cases. They run in separate directories for the optional reproduction exercise. Their own licences apply to those downloads. No solver sources from them are included in this package.

| Project and contributors | Connection to this work | Revision used for testing |
| --- | --- | --- |
| [pySailingVLM](https://orgsailingvlm.github.io/vlmbook/chapters/description/theory.html), Zuzanna Wieczorek and Grzegorz Gruszczyński | Vortex lattice, pressure difference from panel forces, swept-wing fixture | [99d53f4](https://github.com/orgSailingVLM/pySailingVLM/blob/99d53f4833d903e3d1c2d01197efcb33fca8d4b3/pySailingVLM/tests/test_validation.py) |
| [CN-AeroModels](https://lheea.gitlab.io/CN-AeroModels/), Aurélien Babarit, LHEEA, Centrale Nantes | Interactions between sail units and sectional load aggregation | [f2ec386](https://gitlab.com/lheea/CN-AeroModels/-/tree/f2ec3867988fe94df1e34e3c34f3de310ebf3ffe) |
| [xWASP_CN](https://lheea.gitlab.io/xwasp_cn/), LHEEA, Centrale Nantes and CNRS | Separation of aerodynamic loads from the vessel equilibrium problem | [7dca0ad](https://gitlab.com/lheea/xwasp_cn/-/tree/7dca0ad7e1e3a72bc72049d39b8d91a3a3050dc6) |

The [download manifest](validation/sources.json) pins source archives and SHA-256 digests, including build dependencies. [xdyn.py](validation/xdyn.py) retrieves the Sirehna xdyn runtime needed by xWASP_CN. The [validation protocol](VALIDATION.md) distinguishes a direct comparison with pySailingVLM from the separate upstream test runs.

The two [replay fixtures](tests/README.md) are synthetic numerical outputs from the SL-Mar kernel. They contain no third-party trial records.
