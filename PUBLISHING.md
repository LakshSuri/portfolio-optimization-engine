# Publication Checklist

## Local validation

- Install dependencies in an isolated environment.
- Run the complete automated test suite.
- Review all eight application workspaces.
- Verify the 20% binding allocation constraint.
- Review the recorded figures and datasets.

## Repository preparation

- Confirm the repository name and default branch.
- Review all staged files.
- Verify that local environments and secrets are excluded.
- Review rendered documentation and research figures.
- Preserve existing repository history.

## Automated validation

- Confirm successful Python 3.12 and 3.14 workflow runs.
- Review CodeQL analysis results.
- Enable private vulnerability reporting.
- Review dependency changes individually.

## Application deployment

Use app.py as the Streamlit entry point.

The application requires no secret credentials.

Verify the deployment in a signed-out browser before publishing
the application URL.

## Release

Create the initial stable release after successful validation.

Verify the release target, technical report and experimental files.

Update the Coding Journey portfolio after confirming deployment.
