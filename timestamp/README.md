# Timestamps

These files give evidence of when the colouring existed. There are two sets.

## 9 December 2026: timestamps of the colouring file itself

Both of these are made directly from `graph/r5-10.txt`, whose SHA-256 is `2b258cc8976d10b72fa89a22943cc6b66549429dbb6b8aa1e5742c1e62a1a312`, so you can check them against that file. The DigiCert check relies on your system's list of trusted certificate authorities, and a full OpenTimestamps check needs Bitcoin block data you trust.

**DigiCert signed timestamp (RFC 3161), 2026-12-09 12:04:07 UTC.** File `r5-10.txt.digicert.tsr`. Run this in this folder. A valid token prints `Verification: OK`. The `-CAfile` path is the system certificate store on Debian and Ubuntu; use your system's own on other platforms.

```sh
openssl ts -verify -data ../graph/r5-10.txt -in r5-10.txt.digicert.tsr \
  -CAfile /etc/ssl/certs/ca-certificates.crt
```

**OpenTimestamps receipt, anchored in the Bitcoin block chain.** File `r5-10.txt.ots`, created on 9 December 2026. It names Bitcoin block 979422, mined at 2026-12-09 12:10:39 UTC. With the OpenTimestamps client and access to a Bitcoin node:

```sh
ots verify -f ../graph/r5-10.txt r5-10.txt.ots
```

Without a node, `ots info r5-10.txt.ots` prints the Bitcoin block height the receipt points to, and the site <https://opentimestamps.org> can check a receipt against the file in the browser.

## 4 December 2026: timestamps of a manifest that lists the colouring

On 4 December 2026 the SHA-256 of `graph/r5-10.txt` was written into a manifest file, and the manifest was timestamped twice. The manifest's SHA-256 is `ee515336f6192131069ec29d7d2e409db28f8162199b150ebccdc35ac9b40916`.

**FreeTSA signed timestamp (RFC 3161), 2026-12-04 19:49:04 UTC.** File `manifest-20261204.freetsa.tsr`.

```sh
openssl ts -verify \
  -digest ee515336f6192131069ec29d7d2e409db28f8162199b150ebccdc35ac9b40916 \
  -in manifest-20261204.freetsa.tsr -CAfile freetsa-cacert.pem -untrusted freetsa-tsa.crt
```

This command trusts the FreeTSA root certificate supplied here. To check the issuer independently, compare the fingerprint of that certificate with one obtained from FreeTSA directly.

**OpenTimestamps receipt.** File `manifest-20261204.txt.ots`. It names four Bitcoin blocks. The earliest is block 978791, mined at 2026-12-04 20:39:26 UTC. The others are 978798, 978828 and 978834.

```sh
ots verify -d ee515336f6192131069ec29d7d2e409db28f8162199b150ebccdc35ac9b40916 manifest-20261204.txt.ots
```

What you can check from this repository: that both tokens are valid timestamps of that manifest digest. What you cannot check from this repository: that the manifest lists the colouring's SHA-256. The manifest file is not published here. It is available from the authors on request.
