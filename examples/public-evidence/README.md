# Public demonstration fixture

Source: [U.S. National Archives, Bill of Rights transcript](https://www.archives.gov/founding-docs/bill-of-rights-transcript), Fourth Amendment. U.S. government public-domain text. The second quotation deliberately replaces probable cause with reasonable suspicion; it is a constructed demonstration, not an observed model output. The first quotation is unchanged.

Run `machines verify examples/public-evidence/bundle.json --report report.html --badge quote-check.svg`. Expected: one exact match, one rejection, exit 1. Location refers to the supplied transcript fixture, not coordinates in the archival image. Use the existing public Quote Check for the same example.
