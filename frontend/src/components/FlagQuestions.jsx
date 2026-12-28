// Tap-to-ask questions under each finding. Every answer is prewritten (no AI).
const questions = {
  en: ["Why was this flagged?", "Could this charge be correct?", "What should I ask the hospital?"],
  hi: ["यह क्यों चिह्नित हुआ?", "क्या यह शुल्क सही हो सकता है?", "मुझे अस्पताल से क्या पूछना चाहिए?"],
  te: ["ఇది ఎందుకు గుర్తించబడింది?", "ఈ ఛార్జీ సరైనదే కావచ్చా?", "నేను ఆసుపత్రిని ఏమి అడగాలి?"],
};

// Each entry: [why it was flagged, could it be correct, what to ask]
const answers = {
  C1: {
    en: ["Quantity × rate does not match the billed amount.", "Possibly. A discount, package price or rounding may explain it, or a value may have been read wrongly. Check your paper bill.", "How was the amount of {amount} for {item} calculated? Quantity × rate gives {expected}."],
    hi: ["मात्रा × दर, बिल की राशि से मेल नहीं खाती।", "हो सकता है। छूट, पैकेज मूल्य या राउंडिंग इसका कारण हो सकता है, या कोई मान गलत पढ़ा गया हो सकता है। अपना कागज़ी बिल देखें।", "{item} की राशि {amount} कैसे निकाली गई? मात्रा × दर से {expected} आता है।"],
    te: ["పరిమాణం × ధర, బిల్లులోని మొత్తంతో సరిపోలడం లేదు.", "కావచ్చు. తగ్గింపు, ప్యాకేజీ ధర లేదా రౌండింగ్ కారణం కావచ్చు, లేదా ఒక విలువ తప్పుగా చదివి ఉండవచ్చు. మీ కాగితం బిల్లు చూడండి.", "{item} కోసం {amount} ఎలా లెక్కించారు? పరిమాణం × ధర ప్రకారం {expected} వస్తుంది."],
  },
  C2: {
    en: ["The listed items do not add up to the subtotal.", "Possibly. Some items may be missing from the list, or a value may have been read wrongly.", "Which items make up the subtotal of {stated}? The listed items add up to {computed}."],
    hi: ["सूची की प्रविष्टियों का जोड़ उप-योग से मेल नहीं खाता।", "हो सकता है। कुछ प्रविष्टियाँ सूची में न हों, या कोई मान गलत पढ़ा गया हो।", "{stated} के उप-योग में कौन-कौन से शुल्क शामिल हैं? सूची का जोड़ {computed} है।"],
    te: ["జాబితాలోని అంశాల మొత్తం ఉప మొత్తంతో సరిపోలడం లేదు.", "కావచ్చు. కొన్ని అంశాలు జాబితాలో లేకపోవచ్చు, లేదా ఒక విలువ తప్పుగా చదివి ఉండవచ్చు.", "{stated} ఉప మొత్తంలో ఏ అంశాలు ఉన్నాయి? జాబితాలోని అంశాల మొత్తం {computed}."],
  },
  C3: {
    en: ["The total or balance does not match the other amounts on the bill.", "Possibly. A charge, tax or payment may not be shown clearly on the bill.", "Please explain how {stated} was calculated. The figures on the bill give {expected}."],
    hi: ["कुल या बकाया राशि बिल की दूसरी राशियों से मेल नहीं खाती।", "हो सकता है। कोई शुल्क, कर या भुगतान बिल में साफ़ न दिखाया गया हो।", "{stated} की गणना कैसे हुई, कृपया समझाएँ। बिल के आँकड़ों से {expected} आता है।"],
    te: ["పూర్తి లేదా బాకీ మొత్తం బిల్లులోని ఇతర మొత్తాలతో సరిపోలడం లేదు.", "కావచ్చు. ఒక ఛార్జీ, పన్ను లేదా చెల్లింపు బిల్లులో స్పష్టంగా చూపి ఉండకపోవచ్చు.", "{stated} ఎలా లెక్కించారో వివరించండి. బిల్లులోని అంకెల ప్రకారం {expected} వస్తుంది."],
  },
  C4: {
    en: ["The same entry appears more than once with identical details.", "Yes. A test or service may really have been done more than once.", "Was {item} done {count} times on {date}? Please share the records."],
    hi: ["एक ही प्रविष्टि समान विवरण के साथ एक से अधिक बार है।", "हाँ। कोई जाँच या सेवा सच में एक से अधिक बार हुई हो सकती है।", "क्या {date} को {item} {count} बार हुआ था? कृपया रिकॉर्ड दें।"],
    te: ["ఒకే నమోదు అవే వివరాలతో ఒకటి కంటే ఎక్కువసార్లు ఉంది.", "అవును. ఒక పరీక్ష లేదా సేవ నిజంగానే ఒకటి కంటే ఎక్కువసార్లు జరిగి ఉండవచ్చు.", "{date} న {item} {count} సార్లు జరిగిందా? దయచేసి రికార్డులు ఇవ్వండి."],
  },
  C5: {
    en: ["Two very similar entries have the same date and amount.", "Yes. They may be two different services with similar names.", "Are {item_a} and {item_b} on {date} two separate services?"],
    hi: ["दो मिलती-जुलती प्रविष्टियों की तारीख और राशि एक जैसी है।", "हाँ। ये मिलते-जुलते नाम वाली दो अलग सेवाएँ हो सकती हैं।", "क्या {date} की {item_a} और {item_b} दो अलग सेवाएँ हैं?"],
    te: ["చాలా పోలిన రెండు నమోదులకు ఒకే తేదీ, ఒకే మొత్తం ఉన్నాయి.", "అవును. అవి పోలిన పేర్లు ఉన్న రెండు వేర్వేరు సేవలు కావచ్చు.", "{date} న ఉన్న {item_a}, {item_b} రెండు వేర్వేరు సేవలా?"],
  },
  C6: {
    en: ["The same description appears more than once on one date.", "Yes. Repeated doses or visits on one day can be normal.", "Why is {item} listed {count} times on {date}?"],
    hi: ["एक ही तारीख पर एक ही विवरण एक से अधिक बार है।", "हाँ। एक दिन में दोबारा दवा या विज़िट सामान्य हो सकती है।", "{date} को {item} {count} बार क्यों लिखा है?"],
    te: ["ఒకే తేదీన ఒకే వివరణ ఒకటి కంటే ఎక్కువసార్లు ఉంది.", "అవును. ఒకే రోజు మళ్లీ మందులు లేదా విజిట్లు సాధారణమే కావచ్చు.", "{date} న {item} {count} సార్లు ఎందుకు ఉంది?"],
  },
  C7: {
    en: ["This entry is dated outside your hospital stay.", "Possibly. It may be a visit or test before admission or after discharge, or a date may be wrong.", "Why is {item} dated {date}, when the stay was {admission} to {discharge}?"],
    hi: ["इस प्रविष्टि की तारीख आपकी भर्ती अवधि से बाहर है।", "हो सकता है। यह भर्ती से पहले या छुट्टी के बाद की जाँच हो सकती है, या तारीख गलत हो सकती है।", "भर्ती {admission} से {discharge} तक थी, तो {item} की तारीख {date} क्यों है?"],
    te: ["ఈ నమోదు తేదీ మీరు ఆసుపత్రిలో ఉన్న కాలానికి వెలుపల ఉంది.", "కావచ్చు. చేరకముందు లేదా డిశ్చార్జ్ తర్వాత జరిగిన పరీక్ష కావచ్చు, లేదా తేదీ తప్పు కావచ్చు.", "{admission} నుండి {discharge} వరకు ఆసుపత్రిలో ఉంటే, {item} తేదీ {date} ఎందుకు ఉంది?"],
  },
  C8: {
    en: ["The billed room days look higher than the length of stay.", "Yes. Hospitals count room days differently.", "How did you count {billed} room days for a stay of {nights} nights?"],
    hi: ["बिल में कमरे के दिन भर्ती अवधि से अधिक लगते हैं।", "हाँ। अस्पताल कमरे के दिन अलग-अलग तरीके से गिनते हैं।", "{nights} रातों की भर्ती के लिए {billed} दिन कैसे गिने गए?"],
    te: ["బిల్లులోని గది రోజులు ఆసుపత్రిలో ఉన్న కాలం కంటే ఎక్కువగా ఉన్నాయి.", "అవును. ఆసుపత్రులు గది రోజులను వేర్వేరు విధంగా లెక్కిస్తాయి.", "{nights} రాత్రులకు {billed} గది రోజులు ఎలా లెక్కించారు?"],
  },
};

const fill = (text, params) =>
  text.replace(/\{(\w+)\}/g, (match, key) => params?.[key] ?? match);

function FlagQuestions({ flag, lang }) {
  const set = answers[flag.check]?.[lang];
  if (!set) return null;

  return (
    <div style={{ margin: "12px 0" }}>
      {questions[lang].map((question, index) => (
        <details key={question} style={{ marginBottom: 8 }}>
          <summary style={{ cursor: "pointer", fontWeight: 600 }}>{question}</summary>
          <p>{fill(set[index], flag.params)}</p>
          {index === 0 && flag.calculation.map((line) => <p key={line}>{line}</p>)}
        </details>
      ))}
    </div>
  );
}

export default FlagQuestions;