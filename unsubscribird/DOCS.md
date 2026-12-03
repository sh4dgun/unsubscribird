# un-subscribird (HTTPS clips patch)

See the upstream documentation: https://github.com/jbuck2005/unsubscribird/blob/main/addon/DOCS.md

This build adds two options (jbuck2005/unsubscribird#75):

* **Home Assistant address for clips** (`ha_url`): where clips are downloaded from. Empty = `http://homeassistant:8123`.
* **Home Assistant CA certificate** (`ha_ca_cert`): the PEM of your own CA, if that address uses one. The one-line box
  is fine. Never paste a private key.
