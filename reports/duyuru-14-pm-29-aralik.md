# Duyuru 14 · 29 Aralık 2026 PM kontrolü

Rüveyda Başboğa · Son teslim 30 Aralık 2026 saat 23.59

## Ajan 2 ve birleşik sürüm

[28 Aralık Codex oturumunu](../runs/20261228T123205815993Z-5db9e358/) güncel main üzerinde kontrol ettim. [Birleşik sürümün testleri](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/52296909188) Windows, Ubuntu ve macOS üzerinde geçti. [Ajan 2 PR #97](https://github.com/MAKU-VBA-GBT-II/group-c/pull/97) ve [Ajan 1 PR #98](https://github.com/MAKU-VBA-GBT-II/group-c/pull/98) onayla birleşti. [Çekirdek ve panel PR #99](https://github.com/MAKU-VBA-GBT-II/group-c/pull/99) birleşti ancak GitHub incelemelerinde kayıtlı onay görünmüyor.

| Döviz | Sabit eşik | İşlem | İnceleme gerekli | Piyasa ile uyumlu |
|---|---:|---:|---:|---:|
| USD | 20.981,53 | 250 | 9 | 241 |
| EUR | 22.103,20 | 250 | 6 | 244 |

Banka CSV’si, [Ajan 2 çıktısı](../runs/20261228T123205815993Z-5db9e358/ajan2-t0.json) ve [nihai raporda](../runs/20261228T123205815993Z-5db9e358/rapor-t0.json) 500 benzersiz işlem kimliği, tutar ve döviz eşleşti. Her işlemde önceki kur ve değişim oranı mevcut. [Ajan 3 onay verdi](../runs/20261228T123205815993Z-5db9e358/ajan3-t0.json).

29 Aralık'ta kayıtlı eşiklerle Python üzerinden tekrarladığım analiz aynı JSON içeriğini üretti. Ajan 2'nin 12 testi geçti. [Bozuk girdide](../data/ajan2-bozuk-girdi.json) eksik `$.kurlar[0].alis_kuru_try.uretim_zamani` alanı [red zarfıyla](../data/ajan2-red.json) bildirildi ve çıkış kodu 2 oldu.

## Kapanış takibi

- [#92](https://github.com/MAKU-VBA-GBT-II/group-c/issues/92) · [Grafik, veri ve kod](../visuals/kutu-grafigi.md) #96 ile birleşti. [Rüveyda](https://github.com/MAKU-VBA-GBT-II/group-c/issues/92#issuecomment-8146867619) ve Hiranur yanıtladı. Melih ve Gürol kendi yorumlarını ekleyecek.
- [#93](https://github.com/MAKU-VBA-GBT-II/group-c/issues/93) · [Koşu bağlantısı](https://github.com/MAKU-VBA-GBT-II/group-c/issues/93#issuecomment-8150538283) yayımlandı. 29 Aralık kontrolünde hem `final` hem de `main` [9a75929](https://github.com/MAKU-VBA-GBT-II/group-c/commit/9a75929) sürümünü gösteriyor. Kapanıştan önce #99 için inceleme durumunu netleştirin.
- [#94](https://github.com/MAKU-VBA-GBT-II/group-c/issues/94) · [Ajan 2 anlatımı](https://github.com/MAKU-VBA-GBT-II/group-c/issues/94#issuecomment-8146949933) ve Ajan 1 hazır. Gürol denetimi, Melih bütün akışı anlatacak. Birlikte prova sonrası gerçekleşen tarih yoruma eklenecek.
- [#95](https://github.com/MAKU-VBA-GBT-II/group-c/issues/95) · [PR #102](https://github.com/MAKU-VBA-GBT-II/group-c/pull/102) kapsamında Mistral Vibe ile [üç ajanlı canlı koşu](https://github.com/MAKU-VBA-GBT-II/group-c/tree/493604d9099472287ee57de3664c9f070bbdc088/runs/20261229T093911789279Z-3c97d257) tamamlandı. Tam CSV denetimi ilk turda onaylandı. [Karşılaştırmada](https://github.com/MAKU-VBA-GBT-II/group-c/blob/493604d9099472287ee57de3664c9f070bbdc088/docs/coklu-arac-testi.md) aynı girdiler ve eşiklerle 500 işlemin tamamında kararlar eşleşti. Her iki araç da 485 işlemi piyasa ile uyumlu, 15 işlemi açıklanamayan işlem olarak etiketledi.

| Araç | Süre | İzin sayısı |
|---|---:|---:|
| Codex | 146,98 saniye | 3 |
| Mistral Vibe | 278,12 saniye | 12 |

## PR ve sürüm kontrolü

29 Aralık kontrolünde [PR #101](https://github.com/MAKU-VBA-GBT-II/group-c/pull/101) ve [PR #102](https://github.com/MAKU-VBA-GBT-II/group-c/pull/102) açıktı. İkisinde de kayıtlı inceleme onayı yoktu. Windows, Ubuntu ve macOS testleri hem [#101 için ddcabbc](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/52391911161) hem de [#102 için 493604d](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/52494691146) sürümünde geçti.

Melih paneldeki Türkçe oturum uyarısını doğrulayacak. PM, inceleme onaylarını ve birleşmeleri takip edecek. Son birleşmeden sonra `final` etiketinin güncel `main` ile eşleştiğini yeniden kontrol edecek.

Kanıt: skills/pm-rapor/SKILL.md becerisini kullanarak GitHub API, Git ve Python ile ürettim.
