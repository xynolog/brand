# What generate.sh draws in: rsvg-convert and Python, from the Debian snapshot
# the base was built from (named in its sources' comments), so every package,
# rsvg-convert's libraries among them, is the version that image's date had.
ARG DEBIAN_IMAGE
FROM $DEBIAN_IMAGE

# Each snapshot comment sits above the URIs line it stands for.
RUN sed -i -E 's|^# (http://snapshot\.debian\.org/\S+)$|URIs: \1|;T;n;d' /etc/apt/sources.list.d/debian.sources \
 && grep -q snapshot.debian.org /etc/apt/sources.list.d/debian.sources \
 && apt-get -o Acquire::Check-Valid-Until=false update -qq \
 && apt-get install -qq --no-install-recommends librsvg2-bin python3 >/dev/null \
 && rm -rf /var/lib/apt/lists/*

COPY renderer/fonts.conf /etc/fonts/local.conf
