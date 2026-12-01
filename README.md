# Trellix / FireEye HX Bulk Acquisition for Google SecOps

Automated Python-based bulk acquisition from Trellix / FireEye HX to support Google SecOps endpoint telemetry collection.

This project automates the HX REST API workflow for submitting bulk acquisitions, with a focus on collecting the required Event Buffer Audit data while avoiding unnecessary forensic acquisition commands.

## Features

- Automated bulk acquisition through the HX REST API.
- Supports configured HX host sets across Windows and Linux environments, where supported by the acquisition configuration.
- Collects only the seven required Event Buffer Audit event types.
- Includes the acquisition comment required by the Google SecOps integration.
- Validates the target host set before acquisition.
- Supports dry-run execution.
- Uses environment variables for API credentials.
- Minimizes unnecessary authentication requests.
- Includes acquisition submission verification.
- Attempts API token cleanup after execution.

## Event Types

The acquisition configuration uses the `stateagentinspector` command to collect the following seven event types:

| Event Type |
|---|
| `ipv4NetworkEvent` |
| `processEvent` |
| `fileWriteEvent` |
| `dnsLookupEvent` |
| `imageLoadEvent` |
| `regKeyEvent` |
| `urlMonitorEvent` |

Only these event types are included in the Event Buffer Audit configuration.

## Requirements

- Python 3.8+
- Trellix / FireEye HX appliance
- HX API account with appropriate permissions
- Network connectivity to the HX appliance
- Python `requests` library

## Installation

Clone the repository:

```bash
git clone https://github.com/CODEMASTERMIHIR/Trellix-FireEye-HX-to-Google-SecOps-Automated-Bulk-Acquisition.git
cd Trellix-FireEye-HX-to-Google-SecOps-Automated-Bulk-Acquisition
```

Install dependencies:

```bash
pip install requests
```

## Configuration

### 1. Configure HX appliance URL

Update the HX appliance URL in the script:

```python
HX_BASE_URL = "https://YOUR-HX-APPLIANCE"
```

### 2. Configure API credentials

Credentials are supplied through environment variables.

**Windows PowerShell:**

```powershell
$env:HX_USERNAME = "YOUR_HX_API_USERNAME"
$env:HX_PASSWORD = "YOUR_HX_API_PASSWORD"
```

**Linux:**

```bash
export HX_USERNAME="YOUR_HX_API_USERNAME"
export HX_PASSWORD="YOUR_HX_API_PASSWORD"
```

### 3. Configure the target host set

Specify the host-set ID and name in the script:

```python
HOSTSET_ID = YOUR_HOSTSET_ID
HOSTSET_NAME = "YOUR_HOSTSET_NAME"
```

Choose the appropriate host set according to your acquisition scope. The script targets the configured host set; configure and execute it separately for other host sets if required.

### 4. Acquisition comment

The script uses the following comment:

```python
COMMENT = "Created by Google SecOps"
```

This comment allows the acquisition to be identified by the Google SecOps integration.

### 5. Dry-run mode

By default, the script uses:

```python
DRY_RUN = True
```

Dry-run mode performs authentication and host-set validation without submitting the acquisition.

After validating the configuration, change it to:

```python
DRY_RUN = False
```

to enable acquisition submission.

## Execution

Run the script:

```bash
python hx_bulk_acquisition.py
```

The script performs the following operations:

1. Reads HX API credentials from environment variables.
2. Authenticates with the HX appliance.
3. Validates the configured host set.
4. Prepares the Event Buffer Audit acquisition configuration.
5. Submits the bulk acquisition when dry-run is disabled.
6. Verifies the acquisition submission.
7. Attempts token cleanup and closes the HTTP session.

## HX API Login Limit

HX may reject API authentication when its web-login limit is reached.

Example:

```text
HTTP 401
Too many web logins, 200 allowed
```

The script avoids automatic authentication retries to prevent unnecessary login requests.

Recommended precautions:

- Avoid running multiple instances simultaneously.
- Check other integrations and automation jobs using HX API accounts.
- Review HX authentication and session logs.
- Investigate the login limit before restarting failed acquisition jobs.

The single-authentication approach reduces unnecessary login requests but does not guarantee that the appliance will never reach its login limit.

## Security Considerations

- Never hardcode API credentials in the source code.
- Do not commit passwords, API tokens, or sensitive appliance information to GitHub.
- Use trusted TLS certificates in production.
- Test acquisitions with a limited host set before expanding the scope.
- Verify the selected host set and event configuration before production execution.

## Disclaimer

This project is intended for authorized security operations, endpoint monitoring, and Google SecOps integration.

Use it only with HX appliances and host sets for which you have explicit authorization.

This is an independently maintained project and is not officially affiliated with Trellix, FireEye, or Google.
