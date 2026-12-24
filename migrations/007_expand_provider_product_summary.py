"""Expand the provider product summary column."""

import argparse
import sys
from pathlib import Path

import mysql.connector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import Config


def main():
    parser = argparse.ArgumentParser(description='Expand provider product summary.')
    parser.add_argument('--apply', action='store_true', help='Apply migration.')
    args = parser.parse_args()

    connection = mysql.connector.connect(**Config.DB_CONFIG)
    cursor = connection.cursor(dictionary=True)
    try:
        schema = Config.DB_CONFIG['database']
        cursor.execute(
            """
            SELECT COLUMN_TYPE
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = %s
              AND TABLE_NAME = 'proveedor'
              AND COLUMN_NAME = 'producto'
            """,
            (schema,),
        )
        row = cursor.fetchone()
        if row is None:
            raise RuntimeError('The proveedor.producto column does not exist.')

        if str(row['COLUMN_TYPE']).lower().startswith('text'):
            print('proveedor.producto: already up to date')
            return

        print(f"proveedor.producto: {row['COLUMN_TYPE']} -> TEXT")
        if args.apply:
            cursor.execute("ALTER TABLE proveedor MODIFY COLUMN producto TEXT NULL")
            connection.commit()
            print('proveedor.producto: migration completed')
        else:
            print('Inspection only. Re-run with --apply to expand this column.')
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


if __name__ == '__main__':
    main()
