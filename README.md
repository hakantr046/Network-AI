# 🛡️ Network AI

Bu proje, cihaz loglarını (Router, Switch, Firewall vb.) saniyeler içinde analiz eden, tamamen yerel çalışan (Offline), akıllı ve siber güvenlik odaklı bir yapay zeka asistanıdır.

## 🚀 Özellikler

- **Otomatik Risk Skorlaması:** OSPF, BGP, bellek sızıntıları ve yetkisiz erişim denemelerini tespit ederek duruma göre bir risk skoru çıkarır.
- **Topoloji Haritalama:** Loglar içindeki IP iletişimlerini çıkararak, hangi cihazların birbiriyle konuştuğunu veya bağlantılarının reddedildiğini görsel (NetworkX/PyVis) bir harita ile sunar.
- **Siber Güvenlik Öncelikli (Local LLM):** Kurumsal verilerin dışarı çıkmaması için, OpenAI uyumlu Yerel (Local) API destekleyen programlarla (Örn: **LM Studio**) bağlantılı olarak *Google Gemma 3* gibi modelleri kendi host makinenizde (*localhost*) çalıştırır.
- **Akıllı Ağ Asistanı:** Çıkan hata raporlarını asistana sorabilir, *“Sorun nedir ve çözümü için cihaza hangi Cisco komutunu girmeliyim?”* şeklinde destek alabilirsiniz.

## 🛠 Kullanılan Teknolojiler

- **Arayüz & Dashboard:** Python / Streamlit
- **Ağ Haritalama:** NetworkX, PyVis
- **Yapay Zeka & RAG:** LangChain, ChromaDB, OpenAI Library
- **Yerel LLM:** LM Studio (Gemma, Llama vb.)

## 💻 Nasıl Çalıştırılır?

1. Bağımlılıkları yükleyin:
```bash
pip install -r requirements.txt
```

2. Arka planda LM Studio'dan "Local Server"ı (*http://localhost:1234/v1*) başlatın.

3. Uygulamayı ayağa kaldırın:
```bash
streamlit run app.py
```

4. Açılan arayüzden test etmek için `enterprise_outage_log.txt` veya benzer bir log (.txt) dosyasını ekleyin ve analizi görüntüleyin.
