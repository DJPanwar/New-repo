from lxml import etree
from datetime import datetime

class AttachmentXMLGenerator:

    def __init__(self):
        self.NSMAP = {
            "dcc": "https://ptb.de/dcc",
            "si": "https://ptb.de/si",
            "ds": "http://www.w3.org/2000/09/xmldsig#"
        }

    def generate_xml(self, data_dict, output_path):
        """
        Create FULL attachment.xml from all Excel JSON fields.
        Every Excel column becomes <dcc:metaData>.
        """

        root = etree.Element("{https://ptb.de/dcc}attachment",
                             nsmap=self.NSMAP,
                             schemaVersion="3.3.0")

        # ------------------------------------------------------
        # 1. Name
        # ------------------------------------------------------
        name_el = etree.SubElement(root, "{https://ptb.de/dcc}name")
        name_c = etree.SubElement(name_el, "{https://ptb.de/dcc}content")
        name_c.text = data_dict.get("attachment_name", "Calibration Attachment")

        # ------------------------------------------------------
        # 2. Description
        # ------------------------------------------------------
        desc_el = etree.SubElement(root, "{https://ptb.de/dcc}description")
        desc_c = etree.SubElement(desc_el, "{https://ptb.de/dcc}content")
        desc_c.text = data_dict.get("attachment_description", "Auto-generated attachment")

        # ------------------------------------------------------
        # 3. DateTime
        # ------------------------------------------------------
        dt_el = etree.SubElement(root, "{https://ptb.de/dcc}dateTime")
        dt_el.text = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

        # ------------------------------------------------------
        # 4. FULL Metadata (AUTO: all Excel columns)
        # ------------------------------------------------------
        meta_list = etree.SubElement(root, "{https://ptb.de/dcc}measurementMetaData")

        skip_fields = {
            "attachment_name",
            "attachment_description",
            "attachment_datetime",
            "binary_file_base64",
            "mime_type"
        }

        for key, value in data_dict.items():
            if key in skip_fields:
                continue
            if value is None or str(value).strip() == "":
                continue

            meta = etree.SubElement(meta_list, "{https://ptb.de/dcc}metaData")

            # name
            mname = etree.SubElement(meta, "{https://ptb.de/dcc}name")
            mname_c = etree.SubElement(mname, "{https://ptb.de/dcc}content")
            mname_c.text = key

            # description / value
            mdesc = etree.SubElement(meta, "{https://ptb.de/dcc}description")
            mdesc_c = etree.SubElement(mdesc, "{https://ptb.de/dcc}content")
            mdesc_c.text = str(value)

        # ------------------------------------------------------
        # 5. Optional Base64
        # ------------------------------------------------------
        if "binary_file_base64" in data_dict:
            binary_el = etree.SubElement(root, "{https://ptb.de/dcc}binaryData")

            mime = etree.SubElement(binary_el, "{https://ptb.de/dcc}mimeType")
            mime.text = data_dict.get("mime_type", "application/pdf")

            bt = etree.SubElement(binary_el, "{https://ptb.de/dcc}base64Content")
            bt.text = data_dict["binary_file_base64"]

        # ------------------------------------------------------
        # Save XML
        # ------------------------------------------------------
        tree = etree.ElementTree(root)
        tree.write(output_path, pretty_print=True,
                   xml_declaration=True, encoding="UTF-8")

        return output_path
