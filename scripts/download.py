"""Fetch the authors' replication package and extract the files the analysis uses.

The package is Harvard Dataverse doi:10.7910/DVN/U3BIHX (CC0), but Dataverse
gates the download behind a guestbook form. Jackson's website serves the same
datav4.0 archive (16,037,457 bytes, the size Dataverse lists) without one.
"""

import hashlib
import urllib.request
import zipfile

from common import RAW, ROOT

URL = "https://web.stanford.edu/~jacksonm/diffusion-science-data.zip"
SHA256 = "f79fe1fee323fe868eb6a666fe651bbbc51e97241733113a1f2f2c2838398433"
ZIP = ROOT / "data" / "diffusion-science-data.zip"

# The individual-level adjacency matrices are 1.9 GB unpacked and unused here.
KEEP = (
    "datav4.0/README.pdf",
    "datav4.0/Stata Replication/",
    "datav4.0/Matlab Replication/India Networks/",
    "datav4.0/Matlab Replication/GMMDiffusion/",
)


def main():
    if not ZIP.exists():
        request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request) as response:
            ZIP.write_bytes(response.read())
    digest = hashlib.sha256(ZIP.read_bytes()).hexdigest()
    if digest != SHA256:
        raise SystemExit(f"checksum mismatch: {digest}")
    with zipfile.ZipFile(ZIP) as archive:
        members = [m for m in archive.namelist() if m.startswith(KEEP)]
        archive.extractall(RAW.parent, members)
    print(f"extracted {len(members)} files to {RAW}")


if __name__ == "__main__":
    main()
