import re
import unicodedata


KEYWORDS = {

    "സാരി": "saree",
    "സാരികൾ": "sarees",
    "കുർത്തി": "kurti",
    "കുർത്തികൾ": "kurtis",
    "ചുരിദാർ": "salwar suit",
    "ബാഗ്": "bag",
    "ഹാൻഡ്ബാഗ്": "handbag",
    "ആഭരണങ്ങൾ": "jewellery",
    "ചെരുപ്പ്": "footwear",
    "മേക്കപ്പ്": "makeup",
    "വില": "price",
    "ഡെലിവറി": "delivery",
    "ഓർഡർ": "order",
    "ഓർഡറുകൾ": "orders",
    "എന്റെ": "my",
    "താഴെ": "under",
    "വേണം": "want",
    "കാണിക്കൂ": "show",

    "saree venam": "show sarees",
    "kurti venam": "show kurtis",
    "bag venam": "show handbags",
    "churidar": "salwar suit",
    "churithar": "salwar suit",
    "cheruppu": "footwear",
    "ente order": "my order",
    "ente orders": "my orders",
    "order evide": "order status",
    "order evideya": "order status",
    "ethra vila": "price",
    "vila": "price",
    "kurav": "under",
    "thazhe": "under",
    "venam": "want",
    "kanikku": "show",

}


def normalize_shopping_language(message):

    if not isinstance(message, str):
        return ""

    message = unicodedata.normalize(
        "NFKC",
        message
    ).casefold()

    message = "".join(

        str(unicodedata.decimal(char))
        if char.isdecimal()
        else char

        for char in message

    )

    for original in sorted(
        KEYWORDS,
        key=len,
        reverse=True
    ):

        pattern = (
            r"(?<!\w)"
            + re.escape(original)
            + r"(?!\w)"
        )

        message = re.sub(
            pattern,
            KEYWORDS[original],
            message
        )

    message = re.sub(
        r"(\d+)\s*(?:rs\.?|rupees?|രൂപ)?\s*under\b",
        r"under \1",
        message
    )

    return " ".join(
        message.split()
    )

