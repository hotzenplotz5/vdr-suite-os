# OS.6 – HTTPS web access

Development 0.1~dev7. Reuse the installed Suite-owned /etc/nginx/snippets/vdr-suite.conf unchanged. Reviewed source: [Suite a967ff4, packaging/nginx/vdr-suite.conf](https://github.com/hotzenplotz5/vdr-suite/blob/a967ff4a60dfed771e0c730b340bb262a9a209fa/packaging/nginx/vdr-suite.conf). The original snippet owns redirects, proxy prefix, headers, cookies, streaming and static compression; the OS adds only a separate TLS server block.

vdr-suite-os-web is read-only by default. Explicit --apply requires an existing certificate and private key path, plus an optional literal listening IP and port (defaults 127.0.0.1:8443). Use a certificate trusted by the intended client and covering the chosen IP/hostname. On a prepared disposable host with real Suite packages and a suitable certificate, the command creates sites-available/vdr-suite-os and its relative sites-enabled symlink only if absent, never modifies other sites or the original snippet. It rejects conflicting existing site/link contents and does not silently replace TLS configuration. It validates existing and new configuration with nginx -t, reloads only an active nginx, and removes only newly created entries on failure. If nginx is inactive, configuration is installed but no service is started. Existing identical configuration is idempotent. Runtime status and authentication must be verified separately.

Development example (not a production instruction):
    vdr-suite-os-web --apply --address 192.168.1.20 --certificate /etc/ssl/site.crt --key /etc/ssl/site.key
    https://192.168.1.20:8443/vdr-suite/

The example IP and paths are placeholders. The default loopback-only listener is not remote LAN access. This slice does not issue certificates, change firewall or daemon listener, expose private provider ports or alter Suite authentication/first-admin logic. It is not automatically invoked yet. Determine native ownership and fresh host setup, real address selection, trusted TLS provisioning and browser first-admin behavior before enabling an automatic LAN site. No mandatory external domain or new authentication mechanism.

Fixtures mock nginx/systemctl and use temporary directories. Test actual nginx validation and HTTPS/SSE/browser access against installed Suite separately. No production changes.
