import com.healthmarketscience.jackcess.Column;
import com.healthmarketscience.jackcess.Database;
import com.healthmarketscience.jackcess.DatabaseBuilder;
import com.healthmarketscience.jackcess.Index;
import com.healthmarketscience.jackcess.Relationship;
import com.healthmarketscience.jackcess.Table;
import java.io.File;
import java.util.List;

/**
 * Verifica un .accdb que construyó AccessBuilder: lista las tablas
 * con sus filas, la llave primaria de cada tabla y las relaciones
 * con integridad referencial. Lo usa tests/test_canasta.py para
 * comprobar que el .accdb no es solo un montón de tablas sueltas.
 *
 * <p>Uso: java VerifyAccess &lt;archivo.accdb&gt;
 * Salida, una línea por hecho, con prefijos TABLE|, PK| y REL|.
 */
public class VerifyAccess {

    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            System.err.println("uso: VerifyAccess <archivo.accdb>");
            System.exit(2);
        }
        Database db = DatabaseBuilder.open(new File(args[0]));
        try {
            for (String tableName : db.getTableNames()) {
                Table table = db.getTable(tableName);
                System.out.println("TABLE|" + tableName + "|"
                    + table.getRowCount());
                for (Index index : table.getIndexes()) {
                    if (index.isPrimaryKey()) {
                        StringBuilder cols = new StringBuilder();
                        for (Index.Column col : index.getColumns()) {
                            if (cols.length() > 0) {
                                cols.append(",");
                            }
                            cols.append(col.getName());
                        }
                        System.out.println("PK|" + tableName + "|"
                            + cols);
                    }
                }
            }
            List<Relationship> rels = db.getRelationships();
            for (Relationship rel : rels) {
                List<Column> fromCols = rel.getFromColumns();
                List<Column> toCols = rel.getToColumns();
                for (int i = 0; i < fromCols.size(); i++) {
                    // Ojo: getFromTable() devuelve el objeto Table,
                    // cuyo toString() vuelca la tabla entera; el
                    // nombre es getName(). Lo mismo con las columnas.
                    System.out.println("REL|" + rel.getFromTable().getName()
                        + "|" + fromCols.get(i).getName() + "|"
                        + rel.getToTable().getName() + "|"
                        + toCols.get(i).getName() + "|"
                        + (rel.hasReferentialIntegrity() ? "RI" : "no-RI")
                        + "|" + rel.getName());
                }
            }
        } finally {
            db.close();
        }
    }
}
