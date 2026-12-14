# Contribute a ship model

An engineer can submit a model, an equation change or independent validation evidence. Once you have the library files, you can check a submission locally with Python, without a simulator or a GitHub account.

## Model files

1. Extract the library ZIP or use an existing checkout. Choose the closest **specification** below and copy the example to a separate working folder.
2. Keep the key names, units and angle conventions given in the specification. Change the model parameters and supply a small operating case. For ship performance, keep the operating cases in a separate CSV.
3. [Check your file](#check-a-file). A pass means that the file follows the exchange rules. It makes no claim about model accuracy, permission to share or compatibility with a live simulator.
4. [Send a contribution](#send-a-contribution) with the model revision, operating domain and evidence available.

| Model specification | Copy this file | Schema | Scope |
| --- | --- | --- | --- |
| [Reduced ship performance model](ship-performance/reduced/SPECIFICATION.md) | [reduced.wmmodel](ship-performance/format/reduced.wmmodel) | [Schema](ship-performance/format/fitted.schema.json) | Fitted, flat SFOC |
| [Full ship performance model](ship-performance/full/SPECIFICATION.md) | [full.wmmodel](ship-performance/format/full.wmmodel) | [Schema](ship-performance/format/fitted.schema.json) | Fitted, variable SFOC |
| [Synchronous rolling](rolling-model/synchronous/SPECIFICATION.md) | [example.json](rolling-model/synchronous/example.json) | [Schema](rolling-model/synchronous/schema.json) | Direct excitation |
| [Parametric rolling](rolling-model/parametric/SPECIFICATION.md) | [example.json](rolling-model/parametric/example.json) | [Schema](rolling-model/parametric/schema.json) | Instability screen |
| [MMG manoeuvring](ship-dynamics/mmg/SPECIFICATION.md) | [example.json](ship-dynamics/mmg/example.json) | [Schema](ship-dynamics/mmg/schema.json) | Planar comparison |
| [Integrated ship dynamics model](ship-dynamics/integrated/SPECIFICATION.md) | [example.json](ship-dynamics/integrated/example.json) | [Schema](ship-dynamics/integrated/schema.json) | Proposed load interface |
| [Sail aerodynamics](sailing-ship-dynamics/sail-aerodynamics/SPECIFICATION.md) | [example.json](sailing-ship-dynamics/sail-aerodynamics/example.json) | [Schema](sailing-ship-dynamics/sail-aerodynamics/schema.json) | Rig and trim |
| [Coupled sailing ship dynamics](sailing-ship-dynamics/coupled/SPECIFICATION.md) | [example.json](sailing-ship-dynamics/coupled/example.json) | [Schema](sailing-ship-dynamics/coupled/schema.json) | Hull and trim |

**Performance** · See the [WindMar file specification](ship-performance/format/README.md). These two UTF-8 JSON files use a restricted, synthetic subset of the native 2.1 envelope. Both load with the local WindMar reader. Keep the example provenance unchanged for fictional studies. For a real model, contact SL-Mar first. Never relabel real records as synthetic.

**Rolling, ship dynamics and sailing** · The six JSON files are proposed review formats. They describe a parameter set and one check case. Use the [adapters](ADAPTERS.md) for numerical cases with installed solvers. Integrated dynamics has a preflight check only. The specification for each model explains which components are covered and which require separate evidence.

| Common JSON key | What to provide |
| --- | --- |
| `exchange_version`, `model` | Keep the example values. They identify the schema and formulation. |
| `revision` | Start at 1. Increment when changing the parameter set or comparison case. |
| `basis` | Choose `synthetic` for invented values, `published` for a source you can cite or `private` for restricted work. This label grants no sharing rights. |
| `domain` | Keep the specified regime. Describe narrower limits in the covering note. Propose extensions separately. |
| `parameters` | Model or loading constants in the units shown in the specification. |
| `case` | One set of test conditions. Put expected results and tolerances in the covering note. |

Use UTF-8, unique keys, finite JSON numbers and no comments. Keep identifying details, source references and reuse terms outside the numerical file. A missing measurement must never be represented as a measured zero.

## Check a file

Use Python 3.10 or later. Run the following from the extracted library root. The installation step needs access to a package source. File checks run locally. Use a Python virtual environment if your system restricts package installation.

```sh
python3 -m pip install "jsonschema>=4"
python3 validate.py --examples
python3 validate.py rolling-model/synchronous/example.json
python3 validate.py ship-performance/format/full.wmmodel --variant full
```

Replace the example path with the path to your copy, for example `python3 validate.py myship.wmmodel`. For a performance file the checker infers the example profile from the number of load points. Use `--variant reduced` or `--variant full` to enforce the one you intend. A production export with extra fields may fail this restricted profile. Do not remove identifying fields and assume the rest is safe to share.

A valid file returns status 0 and its SHA-256. Invalid files return a nonzero status. For example, an unsorted speed table in coupled sailing fails even if the rows have the correct JSON types. A passing model file does not run a simulation. Run `python3 -m unittest test_validate` to exercise the validator on good and bad submissions.

## Send a contribution

Email [contact@slmar.co](mailto:contact@slmar.co) with a subject such as **Model review / synchronous rolling / revision 1**. For a wholly synthetic example you own, attach the checked file. For any operational, confidential or third-party material, send a non-sensitive description first and agree access and reuse before transferring data. Keep private files out of public issues and commits.

- **Model** · Include the formulation, revision, file digest, origin of the parameters, intended use and limits. Give a worked case with expected outputs, units and tolerance.
- **Scientific change** · Identify the equation, proposed change and reference. Include a small synthetic case that exposes the difference.
- **Validation evidence** · Describe the signals, sampling, uncertainty, withheld observations, failures and permitted uses. Keep logs private.

A reviewer should be able to reproduce the calculation, understand what remains untested and identify restrictions on reuse.

## Adding a model

Choose one of the four families in the [catalogue](README.md#catalogue). Use its exact name and identify the specific formulation, solver and vessel parameters separately. Give each model a folder, a README and a standalone **Theoretical view** in LaTeX and PDF. Link both files in the catalogue. Cite the state of the art alongside the equations. Record which sources were available as text, abstract or record. Identify local assumptions, methods proposed for comparison and results actually reproduced. Keep the collected edition in sync.

For a reproducible model release, submit one usable model at a time. Include a README in every directory and a model changelog. Every SPECIFICATION.md must have an **Operational domain** section covering intended use, evidence range, exclusions, extrapolation and known limitations. Include a worked interface example, synthetic inputs and expected results, a reproducible procedure and a report tied to the exact model version. Keep failures and exclusions visible. Preserve earlier reports when the version changes.

For private models, including the full ship performance model and MMG, the code template demonstrates the interface using synthetic data. Keep solver internals and ship coefficients private. Include open datasets only when cleared for redistribution. Use an opaque identifier for any approved vessel profile.
