
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///aprendizajes.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# API para crear categoría
@app.route('/api/categoria', methods=['POST'])
def api_crear_categoria():
    data = request.get_json()
    nombre = data.get('nombre', '').strip()
    descripcion = data.get('descripcion', '').strip()
    if not nombre:
        return jsonify({'success': False, 'error': 'El nombre es obligatorio'}), 400
    nueva = Categoria(nombre=nombre, descripcion=descripcion)
    db.session.add(nueva)
    db.session.commit()
    return jsonify({'success': True, 'id': nueva.id})

# API para crear ítem
@app.route('/api/categoria/<int:categoria_id>/item', methods=['POST'])
def api_crear_item(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    data = request.get_json()
    titulo = data.get('titulo', '').strip()
    descripcion = data.get('descripcion', '').strip()
    if not titulo:
        return jsonify({'success': False, 'error': 'El título es obligatorio'}), 400
    item = Item(titulo=titulo, descripcion=descripcion, categoria=categoria)
    db.session.add(item)
    db.session.commit()
    return jsonify({'success': True, 'id': item.id})

# API para editar categoría
@app.route('/api/categoria/<int:categoria_id>', methods=['PATCH'])
def api_editar_categoria(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    data = request.get_json()
    if 'nombre' in data:
        categoria.nombre = data['nombre']
    if 'descripcion' in data:
        categoria.descripcion = data['descripcion']
    db.session.commit()
    return jsonify({'success': True})

# API para eliminar categoría
@app.route('/api/categoria/<int:categoria_id>', methods=['DELETE'])
def api_eliminar_categoria(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    db.session.delete(categoria)
    db.session.commit()
    return jsonify({'success': True})

# API para editar ítem
@app.route('/api/item/<int:item_id>', methods=['PATCH'])
def api_editar_item(item_id):
    item = Item.query.get_or_404(item_id)
    data = request.get_json()
    if 'titulo' in data:
        item.titulo = data['titulo']
    if 'descripcion' in data:
        item.descripcion = data['descripcion']
    db.session.commit()
    return jsonify({'success': True})

# API para eliminar ítem
@app.route('/api/item/<int:item_id>', methods=['DELETE'])
def api_eliminar_item(item_id):
    item = Item.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    return jsonify({'success': True})

# MODELOS
class Categoria(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    items = db.relationship('Item', backref='categoria', cascade="all, delete-orphan", lazy=True)

    def __repr__(self):
        return f'<Categoria {self.nombre}>'

class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    categoria_id = db.Column(db.Integer, db.ForeignKey('categoria.id'), nullable=False)

    def __repr__(self):
        return f'<Item {self.titulo}>'

# RUTAS
@app.route('/')
def index():
    categorias = Categoria.query.all()
    return render_template('index.html', categorias=categorias)

@app.route('/categoria/nueva', methods=['GET', 'POST'])
def nueva_categoria():
    if request.method == 'POST':
        nombre = request.form['nombre']
        descripcion = request.form['descripcion']
        nueva = Categoria(nombre=nombre, descripcion=descripcion)
        db.session.add(nueva)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('nueva_categoria.html')

@app.route('/categoria/<int:categoria_id>')
def ver_categoria(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    return render_template('detalle_categoria.html', categoria=categoria)

@app.route('/categoria/<int:categoria_id>/item/nuevo', methods=['GET', 'POST'])
def nuevo_item(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    if request.method == 'POST':
        titulo = request.form['titulo']
        descripcion = request.form['descripcion']
        item = Item(titulo=titulo, descripcion=descripcion, categoria=categoria)
        db.session.add(item)
        db.session.commit()
        return redirect(url_for('ver_categoria', categoria_id=categoria.id))
    return render_template('nuevo_item.html', categoria=categoria)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
