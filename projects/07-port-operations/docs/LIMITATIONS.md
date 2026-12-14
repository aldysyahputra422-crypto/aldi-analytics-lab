# Keterbatasan Data & Metodologi — Project 07 (Operasi Pelabuhan)

1. **Granularitas nasional per semester, bukan per pelabuhan/dermaga:**  
   UNCTADstat memublikasikan observasi pada grain `semester × negara × jenis kapal`. Data ini dapat mengidentifikasi segmen kapal mana di Indonesia yang memiliki waktu sandar di atas benchmark, tetapi **tidak dapat** membedakan pelabuhan individu (mis. Tanjung Priok vs Tanjung Perak vs pelabuhan khusus curah) atau memisahkan waktu tunggu labuh (*anchorage waiting time*) dari waktu bongkar muat di dermaga (*berth working time*).
2. **Tidak ada atribusi kausal:**  
   Data observasi ini tidak memuat variabel operasional internal (utilisasi crane, kedalaman alur, cuaca, prosedur kepabeanan, atau kepadatan lapangan penumpukan). Oleh karena itu, seluruh rekomendasi difokuskan pada *prioritas audit* dan *target pemantauan*, bukan klaim penyebab tunggal.
3. **Kesenjangan cakupan nilai hilang resmi UNCTADstat (dipertahankan NULL tanpa imputasi):**
   - **540 baris (`Not available or not separately reported`):** median waktu untuk `Passenger ships` dan `Roll-on/roll-off ships` tidak dilaporkan secara terpisah oleh UNCTADstat (termasuk 24 baris Indonesia).
   - **72 baris `calls` dan 56 baris `median_days` (`Not publishable`):** seluruhnya berasal dari histori **Singapura 2018-S1 s.d. 2021-S2**; perbandingan terhadap Singapura hanya tersedia mulai 2022-S1 s.d. 2023-S2.
4. **Cakupan negara pembanding:**  
   Rilis semesteran UNCTADstat (`US.PortCalls_S`) mencakup **22 negara** + `World`. Beberapa negara ASEAN lain (mis. Malaysia, Thailand, Vietnam) tidak termasuk dalam tabel semesteran ini sehingga pembanding ASEAN yang tersedia adalah **Indonesia, Singapura, dan Filipina**.
5. **Metrik non-aditif:**  
   `median_days` dan `median_hours` adalah median tingkat sel; keduanya tidak dapat dijumlahkan atau dirata-rata tertimbang secara eksak menjadi median gabungan lintas negara tanpa data per kunjungan kapal (AIS mentah).
