# PyTransDecoder

PyTransDecoder identifies candidate coding regions in transcripts and can map them to genomic coordinates.

PyTransDecoder is developed by the [PyTransDecoder project](https://github.com/TransDecoder/PyTransDecoder). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `pytransdecoder` · `0.4.1-r1`

📖 **Usage guide** — See how to install and use this version on [TAFFISH Hub](https://taffish.github.io/en/apps/pytransdecoder/0.4.1-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/pytransdecoder) and [GHCR](https://github.com/taffish/pytransdecoder/pkgs/container/pytransdecoder).

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

PyTransDecoder 0.4.1 has two case-sensitive entry points and includes model presets.

- `pyTransdecoder` runs the full pipeline by default.
- `pytransdecoder` exposes individual subcommands for ORF discovery, prediction, preset creation and genome mapping.

Search databases are external. Use a fresh work directory because checkpoints can hide failed or stale results. An incomplete HMM index can trigger replacement of all four index files.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`, `linux/arm64`.

```sh
taf update
taf install pytransdecoder 0.4.1-r1
```

## Quick Start

Use Python 3 on the host in a fresh writable directory; the artificial `toy.fa` checks file handling only.

```sh
python3 -c 'print(">toy\nATG" + "GCTAACTTTGAA" * 80 + "TAA")' > toy.fa
taf-pytransdecoder-v0.4.1-r1 -t toy.fa -S --complete-orfs-only -O demo
```

Look for `demo/toy.fa.transdecoder.{gff3,bed,pep,cds}` and the `toy.p1` identifier.

## Usage

### Install and check the command

For the indexed release, install the exact packaging version with TAFFISH. To test a local checkout instead, run `taf install --from .` at the project root.

```sh
taf install pytransdecoder 0.4.1-r1
taf-pytransdecoder-v0.4.1-r1 --version
taf-pytransdecoder --help
taf-pytransdecoder -- --help
taf-pytransdecoder pytransdecoder --help
```

The versioned command pins this release. Examples below assume the short command selects it. The wrapper owns the leading `--help`, `--version` and `--compile` options. Use `-- --version` for the default program version. A command name after `--` still selects a program. Case matters.

| Command after `taf-pytransdecoder` | What runs | Principal files |
| --- | --- | --- |
| `-t transcripts.fa -O run1` or `pyTransdecoder -t transcripts.fa -O run1` | Full pipeline | GFF3, BED, peptide FASTA and CDS FASTA |
| `pytransdecoder longorfs` | Candidate enumeration | `longest_orfs.{pep,cds,gff3}`, `base_freqs.dat` and `longorfs.params.json` |
| `pytransdecoder predict` | Prediction from that run | The same four final formats |
| `pytransdecoder build-preset` | Export from a completed run | A new directory with `preset.json` and model files |
| `pytransdecoder genome-map` | Projection of an ORF GFF3 using transcript structures | Genome GFF3 and BED |

Use the exact option spellings shown by each program's help. Only some options accept both underscores and dashes. For the phase CLI version use `pytransdecoder --version`. In 0.4.1, `pytransdecoder longorfs --version` alone exits 2 because it also requires `-t`.

### A local file check

Use a fresh writable directory and Python 3 on the host. This artificial example checks file handling. Its periodic pattern is unsuitable for training a preset.

```sh
python3 -c 'print(">toy\nATG" + "GCTAACTTTGAA" * 80 + "TAA")' > toy.fa
taf-pytransdecoder -t toy.fa -S --complete-orfs-only -O demo
taf-pytransdecoder pytransdecoder longorfs -t toy.fa -O phases
taf-pytransdecoder pytransdecoder predict -t toy.fa -O phases
```

Check `demo/toy.fa.transdecoder.{gff3,bed,pep,cds}` and the corresponding four files under `phases`. In this check the ID is `toy.p1`, the GFF3 span is 1–966 and the BED span is 0–966. The working files and prediction checkpoints live in `toy.fa.transdecoder_dir/` under the selected output directory. Without `-O` they and the final files go to the current directory. Keep the input, genetic code and output directory consistent between separate phases. Use a plain FASTA with unique first words in its headers. Upstream warns that training on fewer than about 1,000 transcripts may be unreliable.

### Safe repeats and shell arguments

Keep original inputs, previous work directories and failure logs separate. Use a new output directory for every independent run. Work paths use the input basename. If checkpoints survive a changed input or missing output, a full run or `predict` may exit successfully while retaining old results or failing to recreate files. Start both phases over in a new directory after changes or failures. Verify all result IDs and sizes. `longorfs`, `build-preset` and `genome-map` can overwrite files.

The following risks apply to both the full `pyTransdecoder` pipeline and `pytransdecoder predict`.

* **Training.** With no eligible ORFs, prediction can fail with `division by zero`. Even when phase 1 found candidates, `--top-orfs-train 0` (`-T 0`) causes the same error and exit 1 if local training runs without a preset or a reusable training checkpoint. An empty preset name still selects local training. Phase 1 files remain on disk. Check them, keep incomplete results separate and use the default count or a positive value on a fresh run. A loaded preset supplies its own training data. Old checkpoints can mask the error.
* **Start refinement.** If execution reaches local start model training without a preset, it can delete an existing `start_refinement.kozak.SKIPPED` in the work directory before the final files are written. The program may write a new marker or leave it absent even on success. Preserve the old directory before rerunning. A loaded preset, `--no-refine-starts` or a refinement checkpoint can bypass this step.

TAFFISH 0.13.0 compiles the argument text into a shell command. Normal host quoting alone can split values containing spaces. Use simple trusted names and inspect `taf-pytransdecoder --compile -t toy.fa`. For POSIX shells on this version, `taf-pytransdecoder -t "'input spaces.fa'" -O "'output spaces'"` preserves inner quotes. Avoid shell metacharacters and untrusted values.

### TAFFISH help

```sh
taf-pytransdecoder-v0.4.1-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/pytransdecoder/0.4.1-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

### Inputs, dependencies and writes

* **Presets.** Select a model explicitly with `--preset`. The wheel contains `apicomplexan`, `ciliate`, `fungus`, `green_alga`, `insect`, `mammal` and `plant`. Each includes `preset.json`, `kozak.tsv`, `hexamer.scores.gz`, `thresholds.tsv.gz` and `training_orfs.cds.gz`. Read the model's metadata for provenance and genetic code, and match `-G`. A local directory with `preset.json` takes priority over a same-named bundled preset. Pass the intended directory explicitly or work away from a conflicting name.
* **Custom presets.** Start with a completed non-preset run. For a run on `mock.fa` under `mock/`, use `taf-pytransdecoder pytransdecoder build-preset -t mock.fa --run-dir mock --name toy --source artificial -o toy-model`. Use a new destination. Verify that `thresholds.tsv.gz` has data rows, then test a fresh read, for example `taf-pytransdecoder -t toy.fa --preset toy-model -O using-model`. With no eligible training data the writer can return success with a header-only table. The next prediction can fail with `list index out of range`.
* **Search.** The full program takes a local protein FASTA via `--blast-search-pep` and uses DIAMOND by default or `makeblastdb` and `blastp` with `--blast-tool blastp`. For `--pfam-search-db` pass a local HMM file. This invokes HMMER. `hmmsearch` and the protein search produce working tables. A search may find no matches. For existing tables use `--retain-blastp-hits` (outfmt 6) and `--retain-pfam-hits` (domain table) on `pytransdecoder predict`.
* **Search failures.** When `pyTransdecoder` runs `--blast-search-pep` with `--blast-tool blastp`, keep the positive default for `--blast-evalue` or supply a positive value. BLAST+ rejects zero (including `-0.0`) and negative values. The pipeline can exit 1 after writing the phase 1 files, a database and an empty `blastp.outfmt6`. Check the exit status before using any table. DIAMOND accepted zero and a negative value in tests. Acceptance alone says nothing about which threshold to use.
* **HMM indexes.** With `pyTransdecoder --pfam-search-db`, one missing sidecar can cause `hmmpress` to replace all four files next to the HMM (`.h3f`, `.h3i`, `.h3m`, `.h3p`). If the HMM directory is read-only and a sidecar is missing, the pipeline can exit 1 after writing the five phase 1 files, with no final results. Standard error may contain invalid UTF-8. Capture stderr as raw bytes and check the process exit status before decoding. A decoding exception can hide that status. Keep originals separate and retry in a fresh output directory with a disposable HMM copy in a writable directory or a complete, matching index set on read-only storage.
* **Mapping.** Use `-t` and `--structures` with corresponding GTF, alignment GFF3, SAM or lowercase `.bam` files. BAM input uses `samtools`. For a separate projection supply `-t`, `--orfs`, `--structures` and a fresh `-o mapped.gff3` to `pytransdecoder genome-map`. Check both the propagation count and the paired BED file. Unmatched IDs can yield success with zero mapped records, even replacing existing files with empty ones. A bad structure file can fail after transcript outputs have been written.
* **Extraction.** `--genome reference.fa --gtf genes.gtf` selects extraction with `gffread` and projection. It takes priority over `-t`. Choose just one input mode. Expect a cDNA FASTA and genome outputs. Work on a copy of the reference because a `.fai` index can be created beside it.

These are project-specific inputs. Mount your own files under their applicable data terms. The wrapper provides no database downloader. All seven preset sets come with the wheel. The tested file paths run offline once the image is present. The image sets `BLAST_USAGE_REPORT=false` to disable [BLAST usage reporting](https://www.ncbi.nlm.nih.gov/books/NBK569858/).

## Technical Details

Release: [v0.4.1-r1](https://github.com/taffish/pytransdecoder/tree/v0.4.1-r1) · [Package manifest](https://github.com/taffish/pytransdecoder/blob/7b137194a1e98f10173f4c78c4f4669c07aa3abb/taffish.toml) · Image: `ghcr.io/taffish/pytransdecoder:0.4.1-r1`

<details>
<summary>Package overview</summary>

`taf-pytransdecoder` runs [PyTransDecoder 0.4.1](https://github.com/TransDecoder/PyTransDecoder/releases/tag/v0.4.1). It identifies candidate coding regions in transcripts and can map them to genome coordinates. The Python package and the Perl package `taf-transdecoder` have separate commands and can coexist.

</details>

<details>
<summary>Backends and paths</summary>

The native file checks used the following combinations. Select an engine through `TAFFISH_CONTAINER_BACKEND`. Keep results in a writable working directory. For external data set the corresponding variable to the example value, substituting your directory, then refer to the files under `/data`.

| Engine | Tested Linux image platforms | Read-only bind |
| --- | --- | --- |
| Docker | amd64, arm64 | `TAFFISH_DOCKER_RUN_ARGS=--volume=/absolute/path:/data:ro` |
| Podman | amd64, arm64 | `TAFFISH_PODMAN_RUN_ARGS=--volume=/absolute/path:/data:ro` |
| Apptainer | amd64 | `TAFFISH_APPTAINER_RUN_ARGS=--bind=/absolute/path:/data:ro` |

Docker uses the caller's UID and GID. Podman also uses `keep-id`. Apptainer runs a read-only SIF as the caller. A virtual machine must be able to see the chosen host path.

</details>

<details>
<summary>Build and redistribution</summary>

Packaging release `0.4.1-r1` uses the unmodified wheel from [upstream commit 9586ea4](https://github.com/TransDecoder/PyTransDecoder/tree/9586ea42f305989bcf3cda6682b7a74e17ad7329). Its SHA-256 is `61366e8f317430f52fbec4bf778de38f9e61535c081be687c0180f8e9aa9ae5c`. The [Dockerfile](docker/Dockerfile) pins the two-platform Python 3.12 base and installs [hash-locked wheels](docker/requirements.txt). Signed Debian trixie packages can change. For each image see `/opt/taffish/wheels.json` and `/opt/taffish/debian.tsv` for the exact downloads and installed package inventory.

* The TAFFISH packaging uses [Apache-2.0](LICENSE). PyTransDecoder and its bundled package data ship under the upstream [BSD 3-Clause notice](LICENSE-PyTransDecoder), copyright 2026 TransDecoder. Retain the notice and disclaimer with redistributions. The authors' names do not imply endorsement. Preserve preset metadata, including the GENCODE attribution in `mammal`.
* Keep the Python, Biopython, NumPy and bundled library notices in the image. The [tqdm notice](LICENSE-tqdm) identifies MPL 2.0 and MIT components. Obtain its matching source from [tqdm 4.67.1](https://pypi.org/project/tqdm/4.67.1/#files).
* The NumPy 2.2.6 wheels in the tested images include libraries outside the Debian inventory. The matching source packages are [gcc-libraries-8.3.1-2.1.1.el7.src.rpm](https://vault.centos.org/7.9.2009/os/Source/SPackages/gcc-libraries-8.3.1-2.1.1.el7.src.rpm) for `libgfortran` on amd64 and arm64, and [gcc-4.8.5-44.el7.src.rpm](https://vault.centos.org/7.9.2009/os/Source/SPackages/gcc-4.8.5-44.el7.src.rpm) for `libquadmath` on amd64 only. Verify the libraries and source availability for each rebuild before redistribution.
* Preserve `/usr/share/doc/*/copyright` and `/usr/share/common-licenses/`. DIAMOND and HMMER include GPL-covered components. When redistributing the image, provide free access to the complete corresponding sources, including Debian patches. Use source package and version from columns 3 and 4 of `/opt/taffish/debian.tsv` to locate them in the [Debian snapshot archive](https://snapshot.debian.org/), including [DIAMOND](https://snapshot.debian.org/package/diamond-aligner/2.1.11-2/) and [HMMER](https://snapshot.debian.org/package/hmmer/3.4%2Bdfsg-2/) for the tested builds. Retain the separate notices for BLAST+, gffread, samtools and their libraries.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: BSD-3-Clause.

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
