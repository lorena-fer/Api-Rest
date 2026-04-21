from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os

app = Flask(__name__)

# -------------------------
# CONFIG DB (FUNCIONA LOCAL Y PRODUCCIÓN)
# -------------------------
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL',
    'sqlite:///inventario.db'
)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -------------------------
# CORS BIEN CONFIGURADO
# -------------------------
CORS(app)

# -------------------------
# MODELOS
# -------------------------
class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    numeroSerie = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.String(200), nullable=False)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)


# -------------------------
# CREAR DB + USUARIO INICIAL
# -------------------------
with app.app_context():
    db.create_all()

    # Crear usuario admin si no existe
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', password='1234')
        db.session.add(admin)
        db.session.commit()


# -------------------------
# LOGIN REAL
# -------------------------
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data"}), 400

    username = data.get('username')
    password = data.get('password')

    user = User.query.filter_by(
        username=username,
        password=password
    ).first()

    if user:
        return jsonify({"ok": True})

    return jsonify({"error": "Credenciales incorrectas"}), 401


# -------------------------
# GET ITEMS
# -------------------------
@app.route('/items', methods=['GET'])
def get_items():
    items = Item.query.all()

    return jsonify([
        {
            "id": i.id,
            "nombre": i.nombre,
            "numeroSerie": i.numeroSerie,
            "descripcion": i.descripcion
        }
        for i in items
    ])


# -------------------------
# AGREGAR ITEM
# -------------------------
@app.route('/items', methods=['POST'])
def add_item():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Datos vacíos"}), 400

    nuevo = Item(
        nombre=data.get('nombre'),
        numeroSerie=data.get('numeroSerie'),
        descripcion=data.get('descripcion')
    )

    db.session.add(nuevo)
    db.session.commit()

    return jsonify({"mensaje": "Agregado correctamente"})


# -------------------------
# ACTUALIZAR ITEM
# -------------------------
@app.route('/items/<int:id>', methods=['PUT'])
def update_item(id):
    data = request.get_json()
    item = Item.query.get(id)

    if not item:
        return jsonify({"error": "No encontrado"}), 404

    item.nombre = data.get('nombre')
    item.numeroSerie = data.get('numeroSerie')
    item.descripcion = data.get('descripcion')

    db.session.commit()

    return jsonify({"mensaje": "Actualizado correctamente"})


# -------------------------
# ELIMINAR ITEM
# -------------------------
@app.route('/items/<int:id>', methods=['DELETE'])
def delete_item(id):
    item = Item.query.get(id)

    if not item:
        return jsonify({"error": "No encontrado"}), 404

    db.session.delete(item)
    db.session.commit()

    return jsonify({"mensaje": "Eliminado correctamente"})


# -------------------------
# INICIAR APP
# -------------------------
if __name__ == '__main__':
    app.run(debug=True)