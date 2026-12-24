"""Build the clarification letter. This is the only place letters are written."""
from .messages import load_locale, template_key
from .rules import inr

CHECK_NAMES = {
    "en": {
        "C1": "Line amount does not add up",
        "C2": "Line items do not add up to the subtotal",
        "C3_total": "Grand total does not reconcile",
        "C3_balance": "Balance does not reconcile",
        "C4": "Identical entry repeated",
        "C5": "Two very similar entries",
        "C6": "Listed more than once on the same date",
        "C7": "Dated outside the stay",
        "C8": "Room days to verify",
    },
    "hi": {
        "C1": "पंक्ति की राशि का हिसाब मेल नहीं खाता",
        "C2": "प्रविष्टियों का योग उप-योग से मेल नहीं खाता",
        "C3_total": "कुल बिल का हिसाब मेल नहीं खाता",
        "C3_balance": "बाकी राशि का हिसाब मेल नहीं खाता",
        "C4": "एक जैसी प्रविष्टि दोहराई गई",
        "C5": "दो मिलती-जुलती प्रविष्टियाँ",
        "C6": "एक ही तारीख पर एक से अधिक बार",
        "C7": "भर्ती अवधि से बाहर की तारीख",
        "C8": "कमरे के दिनों की जाँच",
    },
    "te": {
        "C1": "వరుస మొత్తం లెక్క సరిపోలడం లేదు",
        "C2": "అంశాల మొత్తం ఉపమొత్తంతో సరిపోలడం లేదు",
        "C3_total": "మొత్తం బిల్లు లెక్క సరిపోలడం లేదు",
        "C3_balance": "మిగులు మొత్తం లెక్క సరిపోలడం లేదు",
        "C4": "ఒకే నమోదు మళ్లీ ఉంది",
        "C5": "చాలా పోలిన రెండు నమోదులు",
        "C6": "ఒకే తేదీన ఒకటి కంటే ఎక్కువసార్లు",
        "C7": "ఆసుపత్రిలో ఉన్న కాలానికి వెలుపల తేదీ",
        "C8": "గది రోజులను సరిచూడాలి",
    },
}

PARTY_LABELS = {
    "en": ("Patient name", "Hospital", "Bill number", "Not provided"),
    "hi": ("मरीज़ का नाम", "अस्पताल", "बिल नंबर", "उल्लेख नहीं"),
    "te": ("రోగి పేరు", "ఆసుపత్రి", "బిల్లు నంబర్", "పేర్కొనలేదు"),
}

CONFIRMATION_TEXT = {
    "en": "I have checked the entries marked as checked against the bill. Please verify the details and supporting records.",
    "hi": "मैंने बिल के साथ जाँची गई प्रविष्टियों को देखा है। कृपया विवरण और सहायक रिकॉर्ड की पुष्टि करें।",
    "te": "బిల్లుతో సరిపోల్చి గుర్తించిన అంశాలను నేను పరిశీలించాను. దయచేసి వివరాలు మరియు సంబంధిత రికార్డులను నిర్ధారించండి.",
}


def build_letter(bill, patient_name, flags, lang, checked_flag_ids=None):
    """`flags` must already be localised to `lang`."""
    locale = load_locale(lang)
    text = locale["letter"]
    patient_label, hospital_label, bill_label, missing = PARTY_LABELS[lang]
    descriptions = {item.id: item.description for item in bill.items}
    checked = set(checked_flag_ids or [])

    entries = []
    for number, flag in enumerate(flags, start=1):
        key = template_key(flag)
        lines = [f"{number}. {text['flag_check'].format(check=CHECK_NAMES[lang][key])}"]
        if flag["check"] not in ("C2", "C3"):
            names = ", ".join(dict.fromkeys(descriptions[i] for i in flag["item_ids"]))
            lines.append("   " + text["flag_item"].format(item=names))
        lines.append("   " + flag["message"])
        lines.extend("   " + line for line in flag["calculation"])
        lines.append("   " + text["flag_amount"].format(amount=inr(flag["review_amount"])))
        if flag["id"] in checked:
            lines.append("   " + CONFIRMATION_TEXT[lang])
        entries.append("\n".join(lines))

    return "\n\n".join([
        text["greeting"],
        text["subject"],
        text["introduction"],
        "\n".join([
            f"{patient_label}: {patient_name}",
            f"{hospital_label}: {bill.hospital or missing}",
            f"{bill_label}: {bill.bill_no or missing}",
        ]),
        text["flag_heading"],
        *entries,
        text["request"],
        text["disclaimer"],
        locale["ui"]["limitations"],
        text["closing"],
        text["signature"].format(patient=patient_name),
    ])
