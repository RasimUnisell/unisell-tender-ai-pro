"""Only publicly accessible source pages; no login or paywall bypass."""
SOURCES = [
    {"name":"Dövlət satınalmaları (eTender)","url":"https://etender.gov.az/main/competitions","sector":"Dövlət","mode":"manual"},
    {"name":"Energetika Nazirliyi – tenderlər","url":"https://minenergy.gov.az/en/tenderler","sector":"Dövlət","mode":"html"},
    {"name":"BP / EDP açıq elanlar","url":"https://edp.az/","sector":"Özəl sektor","mode":"html"},
    {"name":"SOCAR elektron satınalma","url":"https://e-procurement.socar.az/","sector":"Özəl sektor","mode":"manual"},
    {"name":"BMT Global Marketplace","url":"https://www.ungm.org/Public/Notice","sector":"Beynəlxalq","mode":"manual"},
]
KEYWORDS = {
    "Kompüter və periferik": ["kompüter","computer","laptop","notebook","printer","monitor","workstation","desktop","scanner","noutbuk","компьютер","принтер"],
    "Server və şəbəkə": ["server","storage","network","switch","router","wi-fi","wi fi","data center","datacenter","şəbəkə","сервер","сеть"],
    "Proqram təminatı": ["software","license","licence","lisenziya","proqram təminatı","erp","crm","sap","microsoft","oracle","лицензи","программ"],
    "Kibertəhlükəsizlik": ["firewall","cyber","security","siem","soc","backup","endpoint","kibertəhlükəsizlik","təhlükəsizlik","информационн"],
    "CCTV və rabitə": ["camera","cctv","video surveillance","access control","kamera","müşahidə","telecom","telekommunikasiya","ip telefoniya","видеонаблюден"],
}

# Dedicated print procurement categories (AZ / EN / RU)
KEYWORDS.update({
    "Printer və çoxfunksiyalı cihazlar": ["printer","принтер","mfp","multifunction","çoxfunksiyalı","çox funksiyalı","мфу","plotter","плоттер","kopirayter","photocopier","surətçıxarma","kseroks","ксерокс","çap cihazı"],
    "Kartric, toner və mürəkkəb": ["kartric","kartridj","katric","kartrij","kartic","cartridge","картридж","toner","тонер","mürəkkəb","ink cartridge","ink bottle","чернила","drum unit","фотобарабан","kartric dolumu","заправка"],
    "Çap avadanlığı və servis": ["çap avadan","çap xidm","çap material","çap qurğu","printing equipment","printing supplies","print service","printer maintenance","printer repair","printer servis","printer təmir","fuser","печатающ","печатное оборудование","ремонт принтер","расходные материалы","skaner","scanner","сканер","etiket printer","label printer","thermal printer","termal printer"],
})
