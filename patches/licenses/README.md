# Other people's code in the patches

A patch quotes lines of the files it changes. Those lines keep their licence:

- files under `recomp-ui/` (in `Terranigma-recomp-ui.patch`: all but our new ones): recomp-ui by Matthew Stanley, MIT: [recomp-ui-MIT.txt](recomp-ui-MIT.txt)
- files under `snesrecomp/`: PolyForm Noncommercial 1.0.0, but for the parts named in its [THIRD_PARTY_ATTRIBUTION](snesrecomp-THIRD_PARTY_ATTRIBUTION.md), above all the console core in `runner/src/snes/` (snesrev, LakeSnes: MIT)
- everything else: the three ports, PolyForm Noncommercial 1.0.0 (NineKain, mrOt4, Benexdrake), and our changes, the same.
- from Babel Recomp by mrOt4 (PolyForm Noncommercial 1.0.0) into the other two games, in `SoulBlazer.patch` and `Terranigma-snesrecomp.patch`: the file `host/snesrecomp_codegen_host_none.c`, unchanged, and about two dozen lines in `runner/src/desktop/host_main.c` (among them `SramAutoFlush`, which writes the battery save to disk soon after it changes). `IllusionOfGaia.patch` changes his port itself and quotes the same function.
