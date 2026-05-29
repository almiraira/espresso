import sqlite3
import sys
from PyQt6 import uic
from PyQt6.QtWidgets import QApplication, QMainWindow, QTableWidgetItem, QWidget


class CoffeeViewer(QWidget):

    def __init__(self):
        super().__init__()
        uic.loadUi("main.ui", self)
        self.load_data()

    def load_data(self):
        try:
            connection = sqlite3.connect("coffee.sqlite")
            cursor = connection.cursor()

            query = """
                SELECT id, sort_name, roast_degree, type_ground_beans, 
                       taste_description, price, package_volume 
                FROM coffee
            """
            result = cursor.execute(query).fetchall()

            headers = [
                "ID",
                "Название сорта",
                "Степень обжарки",
                "Молотый/в зернах",
                "Описание вкуса",
                "Цена (руб.)",
                "Объем упаковки (г)"
            ]
            self.tableWidget.setColumnCount(len(headers))
            self.tableWidget.setHorizontalHeaderLabels(headers)
            self.tableWidget.setRowCount(len(result))

            for row_idx, row_data in enumerate(result):
                for col_idx, value in enumerate(row_data):
                    item = QTableWidgetItem(str(value))
                    self.tableWidget.setItem(row_idx, col_idx, item)

            self.tableWidget.resizeColumnsToContents()
            connection.close()

        except sqlite3.Error as e:
            print(f"Ошибка при работе с базой данных: {e}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CoffeeViewer()
    window.show()
    sys.exit(app.exec())