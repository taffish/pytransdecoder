# Pin the multi-platform Python index. If it disappears, review the replacement
# and both platforms before changing this digest.
FROM python:3.12-slim-trixie@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76

# The signed Debian archive moves. Check both architectures, versions and
# copyright files again after a mirror or package change. Retain the exact
# source package references for the binaries installed in this image.
RUN set -eu; \
    sed -i 's|http://deb.debian.org/|https://deb.debian.org/|g' /etc/apt/sources.list.d/debian.sources; \
    apt-get -o Acquire::Retries=3 update; \
    DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
        diamond-aligner gffread hmmer ncbi-blast+ samtools; \
    rm -rf /var/lib/apt/lists/*; \
    install -d -m 0755 /opt/taffish; \
    dpkg-query -W -f='${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n' > /opt/taffish/debian.tsv

# PyPI serves the exact wheel from the upstream GitHub release. Require all
# hashes and binary wheels. If missing, recover those bytes from the original
# release or review a new lock, never silently substitute a source build.
COPY --chmod=0644 docker/requirements.txt /opt/taffish/
RUN python3 -m pip install --disable-pip-version-check --no-cache-dir --no-compile \
        --only-binary=:all: --require-hashes --timeout 60 --retries 4 \
        --report /opt/taffish/wheels.json -r /opt/taffish/requirements.txt \
    && python3 -m pip check

ENV TAFFISH_ENV=TAFFISH TAFFISH_NAME=pytransdecoder TAFFISH_VERSION=0.4.1 TAFFISH_RELEASE=1 \
    PYTHONDONTWRITEBYTECODE=1 BLAST_USAGE_REPORT=false
WORKDIR /tmp
COPY --chmod=0644 docker/check.py /opt/taffish/
RUN set -eu; \
    for exe in pyTransdecoder pytransdecoder diamond makeblastdb blastp hmmpress hmmsearch gffread samtools; do \
        command -v "$exe"; \
    done; \
    python3 /opt/taffish/check.py short
