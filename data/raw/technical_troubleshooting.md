Technical troubleshooting guide
===============================

Error VPN-104 means the device certificate has expired. Renew the certificate using Device Portal, then reconnect to the approved VPN. If renewal fails, submit a ServiceHub ticket under VPN-SETUP.
Error VPN-140 means the VPN gateway is temporarily unavailable. Retry after 10 minutes; if the problem persists, submit a ServiceHub ticket. Certificate renewal does not resolve VPN-140.
Error AUTH-217 means the account is temporarily locked after repeated failed sign-in attempts. Wait 15 minutes, then use the normal sign-in recovery flow. Error AUTH-271 indicates a missing second-factor enrollment; contact the IT helpdesk to complete enrollment.
Error SYNC-502 indicates insufficient local disk space for the sync client. Free at least 2 GB of space, then restart the client. Error SYNC-520 indicates a server-side sync interruption; do not delete local files to resolve it.
