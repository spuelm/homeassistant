
import logging
import xml.etree.ElementTree as ET
global hass

HASSKEY_fensterConfig = "fenster_config"
logger = logging.getLogger()

tree = ET.parse("/config/configs/fenster.xml")
root = tree.getroot()
config = {}
for rollos in root:
    disabled = (rollos.attrib.get("disabled") is not None) and (rollos.attrib.get("disabled").lower() == "yes")
    if not disabled:
        config[rollos.attrib.get("name")] = rollos.attrib
hass.data[HASSKEY_fensterConfig] = config
logger.info(hass.data.get(HASSKEY_fensterConfig) )

