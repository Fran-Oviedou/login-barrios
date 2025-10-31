from flask import Flask, render_template, request, redirect, url_for, session, flash
from models import db, User, Note
import os

app = Flask(__name__)

# config de la app
app.config['SECRET_KEY'] = 'tu_clave_secreta_aqui_cambiar_en_produccion'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# iniciar la base de datos
db.init_app(app)

# crear las tablas si no existen
with app.app_context():
    db.create_all()


@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """Registro de nuevos usuarios"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # validaciones
        if not username or not email or not password:
            flash('Todos los campos son obligatorios', 'danger')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Las contraseñas no coinciden', 'danger')
            return render_template('register.html')
        
        # verificar si el usuario o email ya existe
        if User.query.filter_by(username=username).first():
            flash('El nombre de usuario ya está en uso', 'danger')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('El email ya esta registrado', 'danger')
            return render_template('register.html')
        
        # crear nuevo usuario
        new_user = User(username=username, email=email, password=password)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registro exitoso. Ya puedes iniciar sesión', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login de usuarios"""
    if request.method == 'POST':
        username_or_email = request.form.get('username_or_email')
        password = request.form.get('password')
        
        if not username_or_email or not password:
            flash('Por favor complete todos los campos', 'danger')
            return render_template('login.html')
        
        # buscar usuario por username o email
        user = User.query.filter(
            (User.username == username_or_email) | 
            (User.email == username_or_email)
        ).first()
        
        if user and user.check_password(password):
            # Iniciar sesion
            session['user_id'] = user.id
            session['username'] = user.username
            flash(f'Bienvenido {user.username}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Usuario o contraseña incorrectos', 'danger')
    
    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    """Página protegida - solo para usuarios autenticados"""
    if 'user_id' not in session:
        flash('Debes iniciar sesión para acceder', 'warning')
        return redirect(url_for('login'))
    
    # obtener notas del usuario
    user = User.query.get(session['user_id'])
    notes = Note.query.filter_by(user_id=user.id).all()
    
    # si no hay notas,crear de ejemplo
    if not notes:
        sample_notes = [
            Note(title='Bienvenida', content='primera nota', user_id=user.id),
            Note(title='Tarea pendiente', content='blabla', user_id=user.id),
            Note(title='Recordatorio', content='no olvides cerrar sesion', user_id=user.id)
        ]
        db.session.add_all(sample_notes)
        db.session.commit()
        notes = sample_notes
    
    return render_template('dashboard.html', user=user, notes=notes)


@app.route('/logout')
def logout():
    """Cerrar sesion"""
    username = session.get('username', 'Usuario')
    session.clear()
    flash(f'Chau, {username}!', 'info')
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)
