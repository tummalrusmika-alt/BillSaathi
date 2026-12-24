import { useSyncExternalStore } from "react";
import en from "../../../locales/en.json";
import hi from "../../../locales/hi.json";
import te from "../../../locales/te.json";

const locales = { en, hi, te };

const words = {
    "Did you know?": ["क्या आप जानते हैं?", "మీకు తెలుసా?"],
      "Only 28% said their hospital bill listed every charge.": ["केवल 28% ने कहा कि उनके अस्पताल बिल में हर शुल्क अलग से लिखा था।", "తమ ఆసుపత్రి బిల్లులో ప్రతి ఛార్జీ విడిగా ఉందని 28% మంది మాత్రమే చెప్పారు."],
  "Review and confirm your bill before running the check.": ["जाँच से पहले अपना बिल देखें और पुष्टि करें।", "తనిఖీకి ముందు మీ బిల్లును సరిచూసి నిర్ధారించండి."],
  "Enter the bill myself": ["बिल खुद भरें", "బిల్లును నేనే నమోదు చేస్తాను"],
  "Want to try BillSaathi first?": ["पहले BillSaathi आज़माना चाहेंगे?", "ముందుగా BillSaathi ప్రయత్నిస్తారా?"],
  "Use a fictional sample hospital bill to explore the features.": ["सुविधाएँ देखने के लिए काल्पनिक नमूना बिल इस्तेमाल करें।", "ఫీచర్లు చూడటానికి కల్పిత నమూనా బిల్లును వాడండి."],
  "Sample bills use saved values, so they work without the AI service.": ["नमूना बिल पहले से सहेजे मान इस्तेमाल करते हैं, इसलिए AI सेवा के बिना चलते हैं।", "నమూనా బిల్లులు ముందే భద్రపరచిన విలువలు వాడతాయి, కాబట్టి AI సేవ లేకుండా పనిచేస్తాయి."],
  "Try Clean Sample": ["साफ़ नमूना आज़माएँ", "సరైన నమూనా ప్రయత్నించండి"],
  "Try Discrepancy Sample": ["अंतर वाला नमूना आज़माएँ", "తేడాల నమూనా ప్రయత్నించండి"],
  "View PDF": ["PDF देखें", "PDF చూడండి"],
  "Please wait...": ["कृपया रुकें...", "దయచేసి వేచి ఉండండి..."],
  "Typed by you": ["आपने भरा", "మీరు నమోదు చేశారు"],
  "Please enter at least one amount.": ["कम से कम एक राशि भरें।", "కనీసం ఒక మొత్తం నమోదు చేయండి."],
  "Please check the bill values.": ["बिल के मान जाँचें।", "బిల్లు విలువలు సరిచూడండి."],
  "Some values could not be read. Check them against your bill.": ["कुछ मान पढ़े नहीं जा सके। अपने बिल से मिलाएँ।", "కొన్ని విలువలు చదవలేకపోయాం. మీ బిల్లుతో సరిచూడండి."],
  "Linked with": ["इससे जुड़ा", "దీనితో సంబంధం"],
  "Please select your hospital bill first.": ["पहले अपना अस्पताल बिल चुनें।", "ముందుగా మీ ఆసుపత్రి బిల్లును ఎంచుకోండి."],
  "Upload failed. Please try again.": ["अपलोड नहीं हुआ। फिर कोशिश करें।", "అప్‌లోడ్ విఫలమైంది. మళ్లీ ప్రయత్నించండి."],
  "The selected file is empty.": ["चुनी गई फ़ाइल खाली है।", "ఎంచుకున్న ఫైల్ ఖాళీగా ఉంది."],
  "The extraction response is incomplete.": ["बिल पढ़ने का जवाब अधूरा है।", "బిల్లు చదివిన ఫలితం అసంపూర్ణంగా ఉంది."],
  "Could not read the bill. Please try again.": ["बिल पढ़ा नहीं जा सका। फिर कोशिश करें।", "బిల్లు చదవలేకపోయాం. మళ్లీ ప్రయత్నించండి."],

  "Supported formats: PDF, JPG and PNG.": ["मान्य फ़ाइलें: PDF, JPG और PNG.", "అనుమతించే ఫైళ్లు: PDF, JPG, PNG."],
  "Maximum size: 10 MB. Maximum pages: 10.": ["अधिकतम आकार: 10 MB. अधिकतम पृष्ठ: 10.", "గరిష్ఠ పరిమాణం: 10 MB. గరిష్ఠ పేజీలు: 10."],
  "Selected file": ["चुनी गई फ़ाइल", "ఎంచుకున్న ఫైల్"],
  "Your bill is sent to Google's Gemini service for extraction. Please review the extracted details before continuing.": ["आपका बिल पढ़ने के लिए Google की Gemini सेवा को भेजा जाता है। आगे बढ़ने से पहले विवरण जाँचें।", "మీ బిల్లు చదవడానికి Google Gemini సేవకు పంపబడుతుంది. కొనసాగించే ముందు వివరాలు సరిచూడండి."],
  "No bill available. Please upload again.": ["कोई बिल नहीं है। फिर अपलोड करें।", "బిల్లు లేదు. మళ్లీ అప్‌లోడ్ చేయండి."],
  "Check the extracted details carefully and correct anything incorrect before running the audit.": ["जाँच से पहले विवरण ध्यान से देखें और गलतियाँ सुधारें।", "తనిఖీకి ముందు వివరాలు జాగ్రత్తగా చూసి తప్పులు సరిచేయండి."],
  "Extraction warnings": ["पढ़ने की चेतावनियाँ", "చదవడంలో హెచ్చరికలు"],
  "Bill details": ["बिल का विवरण", "బిల్లు వివరాలు"],
  "Hospital": ["अस्पताल", "ఆసుపత్రి"],
  "Bill number": ["बिल संख्या", "బిల్లు నంబర్"],
  "Admission date": ["भर्ती की तारीख", "చేరిన తేదీ"],
  "Discharge date": ["छुट्टी की तारीख", "డిశ్చార్జ్ తేదీ"],
  "Bill items": ["बिल की प्रविष्टियाँ", "బిల్లు అంశాలు"],
  "S.No.": ["क्रम", "క్ర.సం."],
  "Description": ["विवरण", "వివరణ"],
  "Category": ["प्रकार", "రకం"],
  "Date": ["तारीख", "తేదీ"],
  "Qty": ["मात्रा", "పరిమాణం"],
  "Rate (Rs.)": ["दर (रु.)", "ధర (రూ.)"],
  "Amount (Rs.)": ["राशि (रु.)", "మొత్తం (రూ.)"],
  "Confidence": ["भरोसा", "విశ్వాసం"],
  "Action": ["क्रिया", "చర్య"],
  "Unknown": ["अज्ञात", "తెలియదు"],
  "Room": ["कमरा", "గది"],
  "Pharmacy": ["दवाइयाँ", "మందులు"],
  "Lab": ["जाँच", "ల్యాబ్"],
  "Procedure": ["प्रक्रिया", "చికిత్స ప్రక్రియ"],
  "Consultation": ["परामर्श", "సంప్రదింపు"],
  "Consumables": ["सामग्री", "వాడుక సామగ్రి"],
  "Other": ["अन्य", "ఇతర"],
  "Check this": ["इसे जाँचें", "ఇది సరిచూడండి"],
  "Remove": ["हटाएँ", "తొలగించు"],
  "+ Add Item": ["+ आइटम जोड़ें", "+ ఐటమ్ చేర్చు"],
  "Bill totals": ["बिल के योग", "బిల్లు మొత్తాలు"],
  "Confirm Bill and Check": ["बिल की पुष्टि करें और जाँचें", "బిల్లు నిర్ధారించి తనిఖీ చేయి"],
  "Please add at least one bill item.": ["कम से कम एक प्रविष्टि जोड़ें।", "కనీసం ఒక అంశం చేర్చండి."],
  "Please enter a description for every bill item.": ["हर प्रविष्टि का विवरण लिखें।", "ప్రతి అంశానికి వివరణ రాయండి."],
  "Review potential discrepancies. Every flagged entry should be verified.": ["संभावित अंतर देखें। हर चिह्नित प्रविष्टि की पुष्टि करें।", "సంభావ్య తేడాలను చూడండి. గుర్తించిన ప్రతి అంశాన్ని ధృవీకరించండి."],
  "The bill was edited. Update the report.": ["बिल बदला गया है। रिपोर्ट अपडेट करें।", "బిల్లు మారింది. నివేదికను నవీకరించండి."],
  "Checking your bill...": ["बिल की जाँच हो रही है...", "బిల్లు తనిఖీ జరుగుతోంది..."],
  "Run Bill Check": ["बिल जाँच चलाएँ", "బిల్లు తనిఖీ చేయి"],
  "Calculation differences": ["गणना के अंतर", "లెక్కల తేడాలు"],
  "Entries to review": ["जाँचने योग्य प्रविष्टियाँ", "సరిచూడవలసిన అంశాలు"],
  "Upper bounds, not money you will definitely recover.": ["ये अधिकतम अनुमान हैं, पक्की वापसी की राशि नहीं।", "ఇవి గరిష్ఠ అంచనాలు, తప్పకుండా తిరిగి వచ్చే డబ్బు కాదు."],
  "Flags found": ["चिह्नित बातें", "గుర్తించిన అంశాలు"],
  "Amount to review": ["जाँच के लिए राशि", "సరిచూడవలసిన మొత్తం"],
  "Listen": ["सुनें", "వినండి"],
  "Stop voice": ["आवाज़ रोकें", "వాయిస్ ఆపండి"],
  "Prepare Clarification Letter": ["स्पष्टीकरण पत्र बनाएँ", "వివరణ లేఖ తయారు చేయండి"],
  "This device has no voice for this language.": ["इस डिवाइस में इस भाषा की आवाज़ नहीं है।", "ఈ పరికరంలో ఈ భాషకు వాయిస్ లేదు."],
  "Voice playback is not supported in this browser.": ["इस ब्राउज़र में आवाज़ की सुविधा उपलब्ध नहीं है।", "ఈ బ్రౌజర్‌లో వాయిస్ సదుపాయం లేదు."],
  "Please enter the patient's name.": ["मरीज़ का नाम लिखें।", "రోగి పేరు రాయండి."],
  "Please select at least one item to ask about.": ["कम से कम एक प्रविष्टि चुनें।", "కనీసం ఒక అంశం ఎంచుకోండి."],
  "Please run the audit again.": ["जाँच दोबारा चलाएँ।", "తనిఖీ మళ్లీ చేయండి."],
  "Could not generate the letter.": ["पत्र नहीं बन सका।", "లేఖ తయారు కాలేదు."],
  "Select the entries you want the hospital to explain. These are potential discrepancies and should be verified.": ["वे प्रविष्टियाँ चुनें जिनके बारे में आप अस्पताल से स्पष्टीकरण चाहते हैं। इनकी पुष्टि ज़रूरी है।", "ఆసుపత్రి వివరించాల్సిన అంశాలను ఎంచుకోండి. వీటిని ధృవీకరించాలి."],
  "Patient name": ["मरीज़ का नाम", "రోగి పేరు"],
  "Items to include": ["शामिल करने की प्रविष्टियाँ", "చేర్చవలసిన అంశాలు"],
  "No audit flags are available.": ["कोई चिह्नित बात नहीं है।", "గుర్తించిన అంశాలు లేవు."],
  "Generating letter...": ["पत्र बन रहा है...", "లేఖ తయారవుతోంది..."],
  "Generate Letter": ["पत्र बनाएँ", "లేఖ తయారు చేయండి"],


  "Printed amount": ["बिल में राशि", "బిల్లులో మొత్తం"],
  "Quantity x unit rate": ["मात्रा x दर", "పరిమాణం x ధర"],
  "Difference": ["अंतर", "తేడా"],
  "Printed line sum": ["पंक्तियों का योग", "వరుసల మొత్తం"],
  "Stated subtotal": ["लिखा उप-योग", "బిల్లులో ఉప మొత్తం"],
  "Calculated total": ["गणना से कुल", "లెక్కించిన మొత్తం"],
  "Printed grand total": ["बिल में कुल", "బిల్లులో పూర్తి మొత్తం"],
  "Calculated balance": ["गणना से बकाया", "లెక్కించిన బాకీ"],
  "Printed balance": ["बिल में बकाया", "బిల్లులో బాకీ"],

  "Upload": ["अपलोड", "అప్‌లోడ్"],
  "Review": ["जाँच", "సమీక్ష"],
  "Report": ["रिपोर्ट", "నివేదిక"],
  "Letter": ["पत्र", "లేఖ"],
  "Welcome to BillSaathi": ["BillSaathi में आपका स्वागत है", "BillSaathi కు స్వాగతం"],
  "Understand your hospital bill with confidence.": ["अपने अस्पताल के बिल को भरोसे से समझें।", "మీ ఆసుపత్రి బిల్లును నమ్మకంగా అర్థం చేసుకోండి."],
  "Upload Hospital Bill": ["अस्पताल का बिल अपलोड करें", "ఆసుపత్రి బిల్లు అప్‌లోడ్ చేయండి"],
  "Supported formats: PDF, JPG, PNG": ["मान्य फ़ाइलें: PDF, JPG, PNG", "అనుమతించే ఫైళ్లు: PDF, JPG, PNG"],
  "Your file is sent to an external AI service (Google Gemini) to be read.": ["आपकी फ़ाइल पढ़ने के लिए बाहरी AI सेवा (Google Gemini) को भेजी जाती है।", "మీ ఫైల్ చదవడానికి బయటి AI సేవ (Google Gemini)కి పంపబడుతుంది."],
  "Reading your bill...": ["आपका बिल पढ़ा जा रहा है...", "మీ బిల్లు చదువుతోంది..."],
  "Upload Bill": ["बिल अपलोड करें", "బిల్లు అప్‌లోడ్ చేయండి"],
  "Please choose a bill first.": ["पहले एक बिल चुनें।", "ముందుగా ఒక బిల్లు ఎంచుకోండి."],
  "Upload failed": ["अपलोड नहीं हुआ", "అప్‌లోడ్ విఫలమైంది"],
  "Upload a bill first.": ["पहले बिल अपलोड करें।", "ముందుగా బిల్లు అప్‌లోడ్ చేయండి."],
  "Review Your Bill": ["अपना बिल जाँचें", "మీ బిల్లును సరిచూడండి"],
  "Check the extracted details and correct any mistakes.": ["निकाले गए विवरण देखें और गलतियाँ सुधारें।", "సేకరించిన వివరాలు చూసి తప్పులు సరిచేయండి."],
  "description": ["विवरण", "వివరణ"],
  "date": ["तारीख", "తేదీ"],
  "qty": ["मात्रा", "పరిమాణం"],
  "unit_rate": ["दर", "ధర"],
  "amount": ["राशि", "మొత్తం"],
  "admission_date": ["भर्ती की तारीख", "చేరిన తేదీ"],
  "discharge_date": ["छुट्टी की तारीख", "డిశ్చార్జ్ తేదీ"],
  "subtotal": ["उप-योग", "ఉప మొత్తం"],
  "discount": ["छूट", "తగ్గింపు"],
  "tax": ["कर", "పన్ను"],
  "grand_total": ["कुल योग", "పూర్తి మొత్తం"],
  "advance": ["अग्रिम", "అడ్వాన్స్"],
  "balance": ["बकाया", "బాకీ"],
  "Please check this line against your bill": ["इस पंक्ति को अपने बिल से मिलाएँ", "ఈ వరుసను మీ బిల్లుతో సరిచూడండి"],
  "Add Item": ["आइटम जोड़ें", "ఐటమ్ చేర్చండి"],
  "Confirm and Check": ["पुष्टि करें और जाँचें", "నిర్ధారించి తనిఖీ చేయండి"],
  "Bill Analysis Report": ["बिल विश्लेषण रिपोर्ट", "బిల్లు విశ్లేషణ నివేదిక"],
  "No report generated yet. Confirm your bill first.": ["अभी रिपोर्ट नहीं बनी। पहले बिल की पुष्टि करें।", "ఇంకా నివేదిక లేదు. ముందుగా బిల్లును నిర్ధారించండి."],
  "Based on the values you confirmed.": ["आपके पुष्टि किए गए मानों पर आधारित।", "మీరు నిర్ధారించిన విలువల ఆధారంగా."],
  "Calculation Differences": ["गणना के अंतर", "లెక్కల తేడాలు"],
  "Worth Reviewing": ["जाँचने योग्य", "సరిచూడవలసినవి"],
  "These are upper bounds, not money you will definitely recover.": ["ये अधिकतम अनुमान हैं, पक्की वापसी की राशि नहीं।", "ఇవి గరిష్ఠ అంచనాలు, తప్పకుండా తిరిగి వచ్చే డబ్బు కాదు."],
  "You changed the bill. This report is out of date.": ["आपने बिल बदला है। यह रिपोर्ट पुरानी है।", "మీరు బిల్లు మార్చారు. ఈ నివేదిక పాతది."],
  "Include in letter": ["पत्र में शामिल करें", "లేఖలో చేర్చండి"],
  "Items checked": ["जाँचे गए आइटम", "తనిఖీ చేసిన అంశాలు"],
  "English copy for the hospital": ["अस्पताल के लिए अंग्रेज़ी प्रति", "ఆసుపత్రి కోసం ఇంగ్లీష్ ప్రతి"],
  "BillSaathi does not decide whether a charge is wrong or what you owe. Some flagged items may be legitimate.": ["BillSaathi यह तय नहीं करता कि कोई शुल्क गलत है या आपको कितना देना है। कुछ चिह्नित आइटम सही भी हो सकते हैं।", "ఏ ఛార్జీ తప్పో, మీరు ఎంత చెల్లించాలో BillSaathi నిర్ణయించదు. కొన్ని గుర్తించిన అంశాలు సరైనవే కావచ్చు."],
  "Update Report": ["रिपोर्ट अपडेट करें", "నివేదిక నవీకరించండి"],
  "Request for Bill Clarification": ["बिल स्पष्टीकरण का अनुरोध", "బిల్లు వివరణ కోసం అభ్యర్థన"],
  "Patient Name": ["मरीज़ का नाम", "రోగి పేరు"],
  "Bill Number": ["बिल संख्या", "బిల్లు నంబర్"],
  "Bill Date": ["बिल की तारीख", "బిల్లు తేదీ"],
  "Letter Preview": ["पत्र का पूर्वावलोकन", "లేఖ ప్రివ్యూ"],
  "Confirm your bill and update the report first.": ["पहले बिल की पुष्टि करें और रिपोर्ट अपडेट करें।", "ముందుగా బిల్లును నిర్ధారించి నివేదికను నవీకరించండి."],
  "Dear Hospital Team,": ["आदरणीय अस्पताल टीम,", "గౌరవనీయులైన ఆసుపత్రి సిబ్బందికి,"],
  "I request clarification regarding certain items in my hospital bill.": ["मैं अपने अस्पताल बिल की कुछ प्रविष्टियों पर स्पष्टीकरण चाहता/चाहती हूँ।", "నా ఆసుపత్రి బిల్లులోని కొన్ని అంశాలపై వివరణ కోరుతున్నాను."],
  "Kindly verify these and share your explanation.": ["कृपया इनकी जाँच करके स्पष्टीकरण दें।", "దయచేసి వీటిని పరిశీలించి వివరణ ఇవ్వండి."],
  "Regards,": ["सादर,", "ఇట్లు,"],
  "Save as PDF": ["PDF सहेजें", "PDFగా సేవ్ చేయండి"],

  "C3": ["कुल या बकाया राशि मेल नहीं खाती", "పూర్తి లేదా బాకీ మొత్తం సరిపోలడం లేదు"],
  "C1": ["पंक्ति का जोड़ मेल नहीं खाता", "వరుస లెక్క సరిపోలడం లేదు"],
  "C2": ["पंक्तियों का योग उप-योग से नहीं मिलता", "వరుసల మొత్తం ఉప మొత్తంతో సరిపోలడం లేదు"],
  "C3_total": ["कुल योग मेल नहीं खाता", "పూర్తి మొత్తం సరిపోలడం లేదు"],
  "C3_balance": ["बकाया राशि मेल नहीं खाती", "బాకీ మొత్తం సరిపోలడం లేదు"],
  "C4": ["एक जैसी प्रविष्टि दोहराई गई है", "ఒకే నమోదు మళ్లీ ఉంది"],
  "C5": ["दो बहुत मिलती-जुलती प्रविष्टियाँ", "చాలా పోలిన రెండు నమోదులు"],
  "C6": ["एक ही तारीख पर एक से अधिक बार", "ఒకే తేదీన ఒకటి కంటే ఎక్కువసార్లు"],
  "C7": ["भर्ती अवधि से बाहर की तारीख", "ఆసుపత్రిలో ఉన్న కాలానికి వెలుపల తేదీ"],
  "C8": ["कमरे के दिन अधिक लगते हैं (गिनने का तरीका अलग हो सकता है)", "గది రోజులు ఎక్కువగా ఉన్నాయి (లెక్కించే విధానం మారవచ్చు)"],
  "The highlighted values do not add up. Compare them with your paper bill. Change a value only if your bill shows something different.": ["चिह्नित मानों का हिसाब मेल नहीं खाता। इन्हें अपने कागज़ी बिल से मिलाएँ। मान तभी बदलें जब आपके बिल में कुछ और लिखा हो।", "గుర్తించిన విలువల లెక్క సరిపోలడం లేదు. వాటిని మీ కాగితం బిల్లుతో సరిచూడండి. మీ బిల్లులో వేరే విధంగా ఉంటేనే విలువను మార్చండి."],
  "Potential discrepancy, please verify.": ["संभावित अंतर, कृपया जाँचें।", "సంభావ్య తేడా, దయచేసి ధృవీకరించండి."]
};

const english = {
  unit_rate: "Rate",
  admission_date: "Admission date",
  discharge_date: "Discharge date",
  grand_total: "Grand total",
  C1: "A line does not add up",
  C2: "The lines do not add up to the subtotal",
  C3: "The total or balance does not match",
  C3_total: "The grand total does not match",
  C3_balance: "The balance does not match",
  C4: "Identical entry repeated",
  C5: "Two very similar entries",
  C6: "Listed more than once on the same date",
  C7: "Dated outside the stay",
  C8: "More room days than the stay suggests (counting can differ)"
};

let lang = localStorage.getItem("lang") || "en";

const listeners = new Set();

const subscribe = (fn) => {
  listeners.add(fn);
  return () => listeners.delete(fn);
};

export const setLang = (next) => {
  if (!["en", "hi", "te"].includes(next)) return;

  lang = next;
  localStorage.setItem("lang", next);

  listeners.forEach((fn) => fn());
};

export function useLang() {
  const current = useSyncExternalStore(subscribe, () => lang);

  const t = (key) => {
    const ui = locales[current].ui;

    if (key.startsWith("errors.")) {
      return (ui.errors[key.slice(7)] || ui.errors.service_unavailable)
        .replace("{max_mb}", "10")
        .replace("{max_pages}", "10");
    }

    if (current === "en") {
      return english[key] || key;
    }

    return words[key]?.[current === "hi" ? 0 : 1] || key;
  };

  return { lang: current, t, ui: locales[current].ui };
}