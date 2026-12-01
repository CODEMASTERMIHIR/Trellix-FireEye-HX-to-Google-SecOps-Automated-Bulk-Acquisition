Trellix / FireEye HX to Google SecOps – Automated Bulk Acquisition

A Python automation script for initiating bulk acquisitions from Trellix / FireEye HX and supporting Google SecOps ingestion.

The script automates the HX REST API workflow, validates the target host set, submits bulk acquisitions, and uses the required acquisition comment:

Created by Google SecOps

The acquisition configuration is designed to collect only the seven specified Event Buffer Audit event types through stateagentinspector.

Features

Automates bulk acquisition using the HX REST API.

Supports targeting configured HX host sets across Windows and Linux environments, subject to the acquisition configuration and HX support.

Collects only the seven specified Event Buffer Audit event types.

Uses the required Google SecOps acquisition comment.

Validates the target host set before submission.

Includes a dry-run mode.

Uses environment variables for credentials.

Uses a single authentication flow per execution.

Prevents overlapping local executions.

Attempts API token cleanup after execution.

Event Types Collected

The acquisition configuration includes only the following seven event types:

Event type

ipv4NetworkEvent

processEvent

fileWriteEvent

dnsLookupEvent

fileWriteEvent

imageLoadEvent

regKeyEvent

urlMonitorEvent

These are collected through the stateagentinspector command. The configuration intentionally excludes unrelated forensic acquisition commands and additional event types.

Requirements

Python 3.8 or later

Trellix / FireEye HX appliance access

HX API account with the required permissions

Network connectivity to the HX API

Python requests library

Installation

Clone the repository:

git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY

Install dependencies:

python -m pip install requests

Configuration

1. HX appliance URL

Configure the HX appliance URL in the script:

HX_BASE_URL = "https://YOUR-HX-APPLIANCE"

2. API credentials

Set credentials through environment variables.

Windows PowerShell:

$env:HX_USERNAME = "YOUR_HX_API_USERNAME"
$env:HX_PASSWORD = "YOUR_HX_API_PASSWORD"

Linux:

export HX_USERNAME="YOUR_HX_API_USERNAME"
export HX_PASSWORD="YOUR_HX_API_PASSWORD"

3. Target host set

Configure the host-set ID and name according to the scope of the acquisition:

HOSTSET_ID = YOUR_HOSTSET_ID
HOSTSET_NAME = "YOUR_HOSTSET_NAME"

Select the appropriate host set for your environment. The script should be configured with the intended host-set scope before execution.

4. Acquisition comment

The script uses:

COMMENT = "Created by Google SecOps"

Keep this exact comment if it is required by your Google SecOps integration.

5. Dry-run mode

The script defaults to:

DRY_RUN = True

This allows authentication and host-set validation without submitting an acquisition.

After reviewing the configuration, change it to:

DRY_RUN = False

to enable submission.

Execution

Run the script:

python hx_bulk_acquisition.py

The script performs the following operations:

Reads the HX API credentials.

Authenticates with the HX appliance.

Validates the configured host set.

Prepares the acquisition configuration.

Submits the bulk acquisition when dry-run is disabled.

Verifies the acquisition comment.

Attempts token cleanup and closes the HTTP session.

HX API Login Limit Considerations

HX may reject authentication when its web-login limit is reached.

Example:

HTTP 401
Too many web logins, 200 allowed

The script avoids unnecessary repeated authentication attempts and does not automatically retry this error.

Recommended precautions:

Avoid running multiple copies simultaneously.

Review other integrations and automation jobs using HX API accounts.

Monitor HX authentication and session logs.

Investigate session limits before restarting failed jobs.

The single-authentication approach reduces unnecessary login requests but cannot guarantee that the appliance will never reach its session limit.

Security Considerations

Never hardcode credentials in the source code.

Do not commit passwords, tokens, or sensitive HX appliance details to GitHub.

Use a trusted TLS certificate in production.

Test with a limited host set before expanding the acquisition scope.

Confirm that the selected host set and acquisition configuration are appropriate for your environment.

Disclaimer

This project is intended for authorized security operations, endpoint monitoring, and integration with Google SecOps.

Use it only against HX appliances and host sets for which you have explicit authorization.

This is an independently maintained automation project and is not an official Trellix, FireEye, or Google product.
