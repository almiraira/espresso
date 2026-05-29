import sqlite3
import sys
from PyQt6 import uic
from PyQt6.QtWidgets import QApplication, QWidget, QDialog, QTableWidgetItem, QMessageBox



class AddEditCoffeeForm(QDialog):
    def __init__(self, parent=None, coffee_id=None, current_data=None):
        super().__init__(parent)
        uic.loadUi("addEditCoffeeForm.ui", self)
        self.coffee_id = coffee_id
        self.saveButton.clicked.connect(self.save_data)

        if self.coffee_id and current_data:
            self.setWindowTitle("Редактировать запись")
            self.sortEdit.setText(current_data[1])
            self.roastEdit.setText(current_data[2])
            self.typeEdit.setText(current_data[3])
            self.tasteEdit.setText(current_data[4])
            self.priceSpin.setValue(float(current_data[5]))
            self.volumeSpin.setValue(float(current_data[6]))
        else:
            self.setWindowTitle("Добавить новую запись")

    def save_data(self):
        sort_name = self.sortEdit.text().strip()
        roast_degree = self.roastEdit.text().strip()
        type_ground_beans = self.typeEdit.text().strip()
        taste_description = self.tasteEdit.text().strip()
        price = self.priceSpin.value()
        package_volume = self.volumeSpin.value()

        if not sort_name or not roast_degree or not type_ground_beans:
            QMessageBox.warning(self, "Ошибка", "Заполните название, обжарку и тип кофе!")
            return

        try:
            connection = sqlite3.connect("coffee.sqlite")
            cursor = connection.cursor()

            if self.coffee_id:
                query = """
                        UPDATE coffee
                        SET sort_name         = ?, \
                            roast_degree      = ?, \
                            type_ground_beans = ?,
                            taste_description = ?, \
                            price             = ?, \
                            package_volume    = ?
                        WHERE id = ? \
                        """
                cursor.execute(query, (sort_name, roast_degree, type_ground_beans,
                                       taste_description, price, package_volume, self.coffee_id))
            else:
                query = """
                        INSERT INTO coffee (sort_name, roast_degree, type_ground_beans,
                                            taste_description, price, package_volume)
                        VALUES (?, ?, ?, ?, ?, ?) \
                        """
                cursor.execute(query, (sort_name, roast_degree, type_ground_beans,
                                       taste_description, price, package_volume))

            connection.commit()
            connection.close()
            self.accept()

        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось сохранить данные: {e}")


class CoffeeViewer(QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi("main.ui", self)

        self.addButton.clicked.connect(self.add_coffee)
        self.editButton.clicked.connect(self.edit_coffee)

        self.load_data()

    def load_data(self):
        try:
            connection = sqlite3.connect("coffee.sqlite")
            cursor = connection.cursor()
            query = """
                    SELECT id, \
                           sort_name, \
                           roast_degree, \
                           type_ground_beans,
                           taste_description, \
                           price, \
                           package_volume
                    FROM coffee \
                    """
            result = cursor.execute(query).fetchall()

            headers = ["ID", "Название сорта", "Степень обжарки", "Молотый/в зернах",
                       "Описание вкуса", "Цена (руб.)", "Объем упаковки (г)"]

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

    def add_coffee(self):
        dialog = AddEditCoffeeForm(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_data()

    def edit_coffee(self):
        selected_rows = self.tableWidget.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Внимание", "Пожалуйста, выберите строчку в таблице!")
            return

        row = selected_rows[0].row()

        coffee_id = int(self.tableWidget.item(row, 0).text())
        current_data = [self.tableWidget.item(row, col).text() for col in range(7)]

        dialog = AddEditCoffeeForm(self, coffee_id=coffee_id, current_data=current_data)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_data()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CoffeeViewer()
    window.show()
    sys.exit(app.exec())