# Job discovery

Configure employer board tokens in private/boards.json as an array of objects with provider (greenhouse or lever), employer and token. Verify tokens on the employer's actual careers page. No employer boards are preconfigured.

Run python job_discovery.py private/boards.json > private/discovery.json.

The output includes jobs and source errors. Unknown compensation, contract duration, work authorization and location eligibility must be reviewed before screening. A remote location label does not establish eligibility. The output is not yet a complete application pipeline. Respect source terms and rate limits; do not bypass access controls.
