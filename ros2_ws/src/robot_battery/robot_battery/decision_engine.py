import csv
from datetime import datetime
import math
import os
import yaml


def load_and_validate_consumption_table(
    table_yaml_path: str,
    battery_params_yaml_path: str,
):
    """Carica tabella_consumi.yaml e verifica la coerenza con battery_params.yaml."""
    if not os.path.isfile(table_yaml_path):
        raise FileNotFoundError(f'File tabella consumi non trovato: {table_yaml_path}')
    if not os.path.isfile(battery_params_yaml_path):
        raise FileNotFoundError(
            f'File parametri batteria non trovato: {battery_params_yaml_path}'
        )

    with open(table_yaml_path, 'r', encoding='utf-8') as f:
        table_data = yaml.safe_load(f)

    with open(battery_params_yaml_path, 'r', encoding='utf-8') as f:
        batt_data = yaml.safe_load(f)

    batt_params = batt_data.get('battery_node', {}).get('ros__parameters', {})
    c_battery = float(batt_params.get('consumo_per_metro', -1.0))
    c_table = float(table_data.get('c', -2.0))

    # Controllo bloccante di coerenza tra modello predittivo e nodo batteria
    if not math.isclose(c_table, c_battery, rel_tol=1e-6, abs_tol=1e-6):
        raise ValueError(
            f'Incoerenza parametro c: tabella_consumi.yaml ha c={c_table}, '
            f'mentre battery_params.yaml ha consumo_per_metro={c_battery}.'
        )

    tratti = table_data.get('tratti', [])
    if len(tratti) != 16:
        raise ValueError(
            f'Attese 16 righe in tabella_consumi.yaml, trovate {len(tratti)}'
        )

    lookup = {}
    for row in tratti:
        da = int(row['da'])
        a = int(row['a'])
        b_nec = float(row['batteria_necessaria'])
        if b_nec > 100.0:
            raise ValueError(
                f'Tratto troppo lungo: WP{da}->WP{a} richiede {b_nec:.1f}% (> 100%).'
            )
        lookup[(da, a)] = row

    metadata = {
        'mondo': table_data.get('mondo', 'sconosciuto'),
        'data': table_data.get('data', ''),
        'c': c_table,
        'm': float(table_data.get('m', 1.2)),
        'riserva': float(table_data.get('riserva', 2.0)),
    }
    return lookup, metadata


def bb_index_to_leg(waypoint_index: int, after_recharge: bool = False):
    """Converte /patrol/waypoint_index (0..8) di Paolo nella coppia (da_wp, a_wp).

    Nel BT di Paolo:
      index 0 -> WP2, index 1 -> WP3, ..., index 7 -> WP9, index 8 -> WP1.
    Se after_recharge=True (ripartenza dalla nicchia WP1), il punto di partenza e' sempre WP1.
    """
    idx = int(waypoint_index)
    if idx < 0 or idx > 8:
        raise ValueError(f'Indice Blackboard /patrol/waypoint_index fuori range [0..8]: {idx}')

    target_wp = 1 if idx == 8 else idx + 2
    if after_recharge:
        source_wp = 1
    else:
        source_wp = 9 if target_wp == 1 else target_wp - 1
    return source_wp, target_wp


class PatrolDecisionEngine:
    """Motore decisionale predittivo 'vado o torno' + logging su registro_decisioni.csv."""

    def __init__(self, consumption_table: dict, csv_path: str = 'registro_decisioni.csv'):
        self.consumption_table = consumption_table
        self.csv_path = csv_path
        self._init_csv()

    def _init_csv(self):
        if not os.path.isfile(self.csv_path):
            parent = os.path.dirname(self.csv_path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(self.csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'ora',
                    'da',
                    'a',
                    'batteria_attuale',
                    'batteria_necessaria',
                    'esito',
                ])

    def evaluate(self, current_wp: int, target_wp: int, battery_pct: float):
        """Valuta il tratto (current_wp -> target_wp) dato il livello batteria in [0..100]."""
        key = (int(current_wp), int(target_wp))
        if key not in self.consumption_table:
            raise KeyError(
                f'Tratto WP{current_wp}->WP{target_wp} non presente in tabella_consumi.yaml'
            )

        required_pct = float(self.consumption_table[key]['batteria_necessaria'])
        can_go = float(battery_pct) >= required_pct
        esito = 'VADO' if can_go else 'TORNO'
        decision_text = (
            f'WP{current_wp}->WP{target_wp}: '
            f'servono {required_pct:.1f}%, ho {battery_pct:.1f}% -> {esito}'
        )
        self._append_csv(current_wp, target_wp, battery_pct, required_pct, esito)
        return can_go, decision_text, required_pct

    def evaluate_from_bb_index(
        self,
        waypoint_index: int,
        battery_pct: float,
        after_recharge: bool = False,
    ):
        """Valuta direttamente a partire da /patrol/waypoint_index (0..8) di Paolo."""
        source_wp, target_wp = bb_index_to_leg(waypoint_index, after_recharge=after_recharge)
        return self.evaluate(source_wp, target_wp, battery_pct)

    def _append_csv(self, da, a, batteria_attuale, batteria_necessaria, esito):
        now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with open(self.csv_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                now_str,
                f'WP{da}',
                f'WP{a}',
                f'{batteria_attuale:.1f}',
                f'{batteria_necessaria:.1f}',
                esito,
            ])


if __name__ == '__main__':
    pkg_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cfg_dir = os.path.join(pkg_dir, 'config')

    table, meta = load_and_validate_consumption_table(
        os.path.join(cfg_dir, 'tabella_consumi.yaml'),
        os.path.join(cfg_dir, 'battery_params.yaml'),
    )
    print(f'Tabella consumi validata (16 tratti) | {meta}')

    csv_tmp = '/tmp/test_registro_decisioni.csv'
    if os.path.exists(csv_tmp):
        os.remove(csv_tmp)

    engine = PatrolDecisionEngine(table, csv_path=csv_tmp)

    # Test basati direttamente sugli indici Blackboard di Paolo (0=WP2 ... 8=WP1)
    bb_test_cases = [
        (0, False, 18.0),   # index 0 -> WP1->WP2 (servono 8.6%) -> VADO
        (1, False, 25.0),   # index 1 -> WP2->WP3 (servono 18.0%) -> VADO
        (2, False, 35.0),   # index 2 -> WP3->WP4 (servono 31.1%) -> VADO
        (3, False, 40.0),   # index 3 -> WP4->WP5 (servono 34.1%) -> VADO
        (4, False, 30.0),   # index 4 -> WP5->WP6 (servono 34.4%) -> TORNO
        (0, True, 100.0),   # ripartenza post-ricarica: index 0 -> WP1->WP2 -> VADO
        (5, False, 30.0),   # index 5 -> WP6->WP7 (servono 27.8%) -> VADO
        (6, False, 25.0),   # index 6 -> WP7->WP8 (servono 21.4%) -> VADO
        (7, False, 15.0),   # index 7 -> WP8->WP9 (servono 11.7%) -> VADO
        (8, False, 6.0),    # index 8 -> WP9->WP1 (servono 5.3%) -> VADO
    ]

    for idx, after_chg, batt in bb_test_cases:
        _, text, _ = engine.evaluate_from_bb_index(idx, batt, after_recharge=after_chg)
        print(f'[bb_index={idx}] {text}')

    print('\n--- Contenuto CSV generato ---')
    with open(csv_tmp, 'r', encoding='utf-8') as f:
        print(f.read())
    os.remove(csv_tmp)