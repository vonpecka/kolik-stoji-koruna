"""Spustí výpočty všech kanálů. S --stahnout nejdřív znovu stáhne zdroje."""
import kanal_3_1_konverze
import kanal_3_2_zajisteni
import kanal_3_3_uvery
import kanal_3_4_kurzove_riziko
import kanal_3_5_statni_dluh
import kanal_5_vklady
import naklady_eura
import vyhody_koruny
import vrstva_2
import synteticka_kontrola

if __name__ == "__main__":
    kanal_3_1_konverze.main()
    kanal_3_2_zajisteni.main()
    kanal_3_3_uvery.main()
    kanal_3_4_kurzove_riziko.main()
    kanal_3_5_statni_dluh.main()
    kanal_5_vklady.main()
    naklady_eura.main()
    vyhody_koruny.main()
    vrstva_2.main()
    synteticka_kontrola.main()
