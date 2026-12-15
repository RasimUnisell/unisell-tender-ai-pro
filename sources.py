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
