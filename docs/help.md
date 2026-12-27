taf-pytransdecoder 0.4.1-r1
Usage:
  taf-pytransdecoder -t transcripts.fa -O run1
  taf-pytransdecoder pyTransdecoder -t transcripts.fa -O run2
  taf-pytransdecoder pytransdecoder COMMAND [OPTIONS]

pyTransdecoder (capital T) runs the full pipeline by default. Lowercase
pytransdecoder runs individual commands. Use plain FASTA with unique first
words in headers and fresh output paths. Models trained on fewer than
about 1,000 transcripts may be unreliable.

Quick start:
  python3 -c 'print(">toy\nATG" + "GCTAACTTTGAA" * 80 + "TAA")' > toy.fa
  taf-pytransdecoder -t toy.fa -S --complete-orfs-only -O demo
Start this artificial file check in an empty directory. Check record IDs in
demo/toy.fa.transdecoder.{gff3,bed,pep,cds}. The work directory is
demo/toy.fa.transdecoder_dir/. Without -O both go in the current directory.

Separate phases:
  taf-pytransdecoder pytransdecoder longorfs -t toy.fa -O phases
  taf-pytransdecoder pytransdecoder predict -t toy.fa -O phases
Use the same input, code and -O. In the work directory longorfs writes
longest_orfs.{pep,cds,gff3}, base_freqs.dat and longorfs.params.json for
predict. To reuse BLAST outfmt 6 and HMMER domain tables, give predict
--retain-blastp-hits and --retain-pfam-hits. The pipeline takes a local HMM
via --pfam-search-db and protein FASTA via --blast-search-pep. It downloads
no databases. With --blast-search-pep and --blast-tool blastp, keep
--blast-evalue positive. Zero or less can cause exit 1, leaving phase 1
files and a database. DIAMOND (default) accepted zero in tests.

Presets and mapping:
  taf-pytransdecoder pytransdecoder build-preset -t mock.fa --run-dir mock --name toy --source artificial -o toy-model
  taf-pytransdecoder -t toy.fa --preset toy-model -O using-model
Use a completed mock.fa run without --preset in mock. The toy.fa example
lacks eligible training records. build-preset can succeed with a header-only
thresholds.tsv.gz. Check for data rows, then reload to catch "list index out of range".
A directory with preset.json overrides a bundled name. See -- --help for
bundled names. Match the genetic code with -G.
  taf-pytransdecoder -t toy.fa --structures toy.gtf -O projected
  taf-pytransdecoder pytransdecoder genome-map -t toy.fa --orfs phases/toy.fa.transdecoder.gff3 --structures toy.gtf -o mapped.gff3
Match GTF, alignment GFF3, SAM or lowercase .bam structures. Check the count
and warnings. Unmatched IDs can give empty genome GFF3 and BED on success.
For gffread extraction use --genome reference.fa --gtf genes.gtf together
instead of -t and --structures. This overrides -t and writes a cDNA FASTA.
Mapping failures may leave earlier files in place.

Protect existing files:
  Keep inputs, old work directories and failure logs. After changes or
  failure, rerun both phases in a fresh directory. Work paths use the input
  basename. In pyTransdecoder and predict, checkpoints can mask failures
  or give success with stale or missing results. Check phase 1 files.
  With no eligible ORFs, prediction can fail with division by zero. Even
  with candidates, --top-orfs-train 0 (-T 0) can cause the same error
  (exit 1) in local training without a loaded preset or training checkpoint.
  Phase 1 files remain. Use a positive count and set partial results aside.
  If either command reaches local start refinement without a preset, it
  can delete start_refinement.kozak.SKIPPED in the work directory before
  final output. The marker may be rewritten or disappear even on success.
  longorfs, genome-map and build-preset may overwrite files. Use new names.
  Use copies of external files. gffread can write a FASTA index.
  With pyTransdecoder --pfam-search-db, one missing HMM sidecar can make
  hmmpress replace all four .h3f/.h3i/.h3m/.h3p files. On read-only storage
  this can cause exit 1 with phase 1 files but no final results. Capture raw
  stderr and check the exit status before decoding. Invalid UTF-8 can hide
  that status. Retry in a fresh output directory with a disposable HMM copy
  in a writable directory or a complete matching index set on read-only storage.
  TAFFISH 0.13.0 compiles argument text into a shell command. Ordinary
  quoting alone can split values with spaces. Prefer simple trusted names.
  To keep inner quotes in a POSIX shell on this version, use for example
    taf-pytransdecoder -t "'input spaces.fa'" -O "'output spaces'"
  Avoid shell metacharacters and untrusted values. Inspect --compile first.

Help and backends:
  taf-pytransdecoder --help
  taf-pytransdecoder --version
  taf-pytransdecoder -- --help
  taf-pytransdecoder pytransdecoder --help
  taf-pytransdecoder pytransdecoder predict --help
  taf-pytransdecoder --compile -t toy.fa
  TAFFISH_CONTAINER_BACKEND=docker taf-pytransdecoder -- --version
  TAFFISH_CONTAINER_BACKEND=podman taf-pytransdecoder -- --version
  TAFFISH_CONTAINER_BACKEND=apptainer taf-pytransdecoder -- --version
The first two commands query the wrapper. Use -- before native short -v.
For phase versions use pytransdecoder --version. longorfs --version still
requires -t. Use exactly the option spellings in each program's help.
A command name after -- still selects that program. For data outside your
working directory or home, set TAFFISH_DOCKER_RUN_ARGS or
TAFFISH_PODMAN_RUN_ARGS to --volume=/absolute/path:/data:ro or
TAFFISH_APPTAINER_RUN_ARGS to --bind=/absolute/path:/data:ro and refer
to /data inside the container. Write results to a separate writable location.
