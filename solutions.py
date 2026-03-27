# Cisco ve genel network hata çözüm önerileri veritabanı

SOLUTIONS = {
    "Down/Up": {
        "title": "Port/Arayüz Kapanma (Down) Hatası",
        "description": "Fiziksel bağlantı, kablo sorunu veya arayüz yapılandırmasından kaynaklı port kapanması.",
        "commands": [
            "show interface [arayüz_adı] status",
            "show interfaces [arayüz_adı] brief",
            "# Arayüzü yeniden başlatmak için:",
            "configure terminal",
            "interface [arayüz_adı]",
            "shutdown",
            "no shutdown"
        ],
        "tips": ["Kabloyu fiziksel olarak kontrol edin.", "Speed/Duplex uyuşmazlığı var mı kontrol edin (`show interface`)."]
    },
    "OSPF": {
        "title": "OSPF Komşuluk (Adjacency) Kopması",
        "description": "OSPF komşuları arasında iletişim koptu. Genellikle hello timer, MTU veya kimlik doğrulama sorunudur.",
        "commands": [
            "show ip ospf neighbor",
            "show ip ospf interface brief",
            "debug ip ospf events",
            "clear ip ospf process"
        ],
        "tips": ["İki router arasındaki subnet mask ve hello/dead timer ayarlarının eşleştiğinden emin olun.", "Arayüzde MTU uyumsuzluğu olup olmadığını kontrol edin."]
    },
    "Security": {
        "title": "Yetkisiz Giriş Seçenekleri (Security/Auth)",
        "description": "SSH, Telnet veya konsol üzerinden başarısız giriş denemeleri veya yetkisiz erişim tespit edildi.",
        "commands": [
            "show run | section line vty",
            "show users",
            "show tcp brief",
            "# SSH yapılandırmasını sıkılaştırmak için:",
            "configure terminal",
            "line vty 0 4",
            "transport input ssh",
            "login local"
        ],
        "tips": ["Saldırgan IP adresini ACL (Access Control List) ile engelleyin.", "Sadece belirli IP'lerin VTY portlarına erişmesine izin verin."]
    },
    "Memory": {
        "title": "Bellek Aşırı Yüklenmesi (MALLOC FAIL)",
        "description": "Cihazın RAM kapasitesi doldu ve yeni bellek tahsisi başarısız oldu. Memory leak veya yoğun trafik belirtisi.",
        "commands": [
            "show processes memory sorted",
            "show memory statistics",
            "clear memory",
            "# Hangi sürecin RAM tükettiğini bulun:"
        ],
        "tips": ["BGP tabloları çok büyümüş olabilir, route filtering uygulayın.", "Eğer süreç 'BGP Router' ise donanım yükseltmesi gerekebilir."]
    }
}

def get_solutions_for_stats(stats_df):
    """Bulunan hata türlerine göre çözüm önerilerini döndürür."""
    if stats_df is None or stats_df.empty:
        return []
    
    suggested = []
    for _, row in stats_df.iterrows():
        hata_turu = row["Hata Türü"]
        adet = row["Adet"]
        
        if adet > 0 and hata_turu in SOLUTIONS:
            suggested.append(SOLUTIONS[hata_turu])
            
    return suggested
