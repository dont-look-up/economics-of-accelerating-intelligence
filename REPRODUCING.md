# Reproduction · draft 0.1

Reference system: macOS, Python 3.14.1 standard library, Node.js, make, shasum. Run in an isolated clean checkout with LF line endings, Python assertions enabled. Use make series for the whole collection. Some scripts overwrite synthetic outputs with their deterministic reconstructions. The final SHA-256 step detects differences, including formatting. On failure retain the diff. No network, private credentials, package installation or paid service is required for these checks.

The root make verify runs the historical pilot alone. make series adds all study calculations and the explorer test. WP01 and the bilateral sample start at archived manual transcriptions. WP02 uses published coefficients. The numeric checks cannot audit inaccessible person-level observations. The tests validate the implemented models and stated identities, not their empirical realism.

For the volume run make paper with Pandoc 3.8.3, XeLaTeX with TikZ and fonts Times New Roman, Menlo and Arial. See publications/build.py for the exact order. The generated build/Research.tex and build/Research.pdf include all manuscripts. PDF metadata, font versions and page breaks can vary. The archived PDF hash applies only to the distributed binary. Recompile in a separate build directory and compare text and mathematical content rather than PDF bytes.

The standalone synthesis/explorer.html works offline in a current browser. Its controls are illustrative. Node checks ten numerical paths against the Python focus grid. It does not substitute for visual browser testing.

Commit references identify public source snapshots. See series/run.json for the verification environment. All results are deterministic. Initial exploration timestamps were not captured per row. The verification time records the collection check and is not a preregistration date.
