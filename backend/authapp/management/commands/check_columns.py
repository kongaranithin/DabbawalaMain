from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Inspect DB table columns for given tables (defaults: authapp_address, authapp_deliverypartner)'

    def add_arguments(self, parser):
        parser.add_argument('--tables', nargs='*', help='Table names to inspect (schema.table or table)')

    def handle(self, *args, **options):
        tables = options.get('tables') or ['authapp_address', 'authapp_deliverypartner']
        with connection.cursor() as cursor:
            introspection = connection.introspection
            for tbl in tables:
                self.stdout.write(self.style.MIGRATE_HEADING(f"\nInspecting table: {tbl}"))
                try:
                    # Try using Django introspection
                    columns = []
                    try:
                        desc = introspection.get_table_description(cursor, tbl)
                        columns = [col.name if hasattr(col, 'name') else col[0] for col in desc]
                    except Exception:
                        # Fallback: try without schema or uppercased
                        try:
                            desc = introspection.get_table_description(cursor, tbl.lower())
                            columns = [col.name if hasattr(col, 'name') else col[0] for col in desc]
                        except Exception:
                            # As last resort, try querying information schema (Oracle / Postgres / MySQL)
                            try:
                                cursor.execute("SELECT column_name FROM user_tab_columns WHERE table_name = :tn", {'tn': tbl.upper()})
                                rows = cursor.fetchall()
                                columns = [r[0] for r in rows]
                            except Exception:
                                try:
                                    cursor.execute("SELECT column_name FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = %s", [tbl])
                                    rows = cursor.fetchall()
                                    columns = [r[0] for r in rows]
                                except Exception as e:
                                    self.stdout.write(self.style.ERROR(f'Could not introspect table {tbl}: {e}'))
                                    continue

                    if not columns:
                        self.stdout.write(self.style.WARNING('No columns found or table does not exist.'))
                        continue

                    for c in columns:
                        self.stdout.write(f' - {c}')
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'Error inspecting {tbl}: {e}'))

        self.stdout.write(self.style.SUCCESS('\nDone.'))
