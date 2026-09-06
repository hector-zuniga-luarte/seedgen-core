
# Instalar entorno virtual desde la raíz del proyecto
```
python -m venv venv
```

# Activar el entorno virtual
```
venv/scripts/activate
```

# Dentro del entorno virtual, actualice pip y setupTools ejecutando
```
python -m pip install --upgrade pip
pip install -U pip setuptools
```

# Instalar las dependencias del proyecto
```
pip install -r requirements.txt
```
# Instala el core en el venv en modo editable. Para simular la importación futura de seedgen_core como paquete

Desde seedgen-core
```
pip install -e .
```

# Correo para pruebas de desarrollo
```
seedgenapi@gmail.com
```