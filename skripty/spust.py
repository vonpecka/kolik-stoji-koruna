"""Spustí výpočty všech kanálů. S --stahnout nejdřív znovu stáhne zdroje."""
import kanal_3_3_uvery
import kanal_3_5_statni_dluh

if __name__ == "__main__":
    kanal_3_3_uvery.main()
    kanal_3_5_statni_dluh.main()
