# 🤝 Guía de Contribución al Proyecto

¡Gracias por tu interés en contribuir al **Sistema de Gestión de Rifa de Alimentos**! Toda sugerencia, corrección de errores o nueva funcionalidad es bienvenida.

---

## 🛠️ Cómo Configurar tu Entorno de Desarrollo

1. **Haz un Fork del repositorio** en GitHub.
2. **Clona tu copia local:**
   ```bash
   git clone https://github.com/TU-USUARIO/rifa-alimentos-python.git
   cd rifa-alimentos-python
   ```
3. **Crea una rama para tu feature:**
   ```bash
   git checkout -b feature/nueva-mejora
   ```
4. **Ejecuta el servidor localmente:**
   ```bash
   python server.py
   ```

---

## 🧪 Pruebas Obligatorias antes de Enviar un PR

El proyecto mantiene altos estándares de calidad (**ISO/IEC 25010** e **ISO/IEC 27001**). Antes de enviar un Pull Request, debes asegurarte de que todas las pruebas pasen al 100%:

```bash
python test_production_and_iso.py
```

Si agregas una nueva funcionalidad crítica, añade su correspondiente caso de prueba en `test_production_and_iso.py`.

---

## 📝 Convención de Commits

Sugerimos utilizar el formato de *Conventional Commits*:
- `feat: Descripción de nueva funcionalidad`
- `fix: Corrección de error o bug`
- `docs: Mejoras en documentación o manuales`
- `test: Nuevos casos de prueba automatizados`
- `refactor: Optimización de código sin alterar comportamiento`

---

## 🚀 Envío del Pull Request (PR)

1. Haz push de tus cambios a tu rama:
   ```bash
   git push origin feature/nueva-mejora
   ```
2. Abre un **Pull Request** en GitHub describiendo detalladamente los cambios realizados.
3. El pipeline de **GitHub Actions** ejecutará las pruebas automáticas en entornos Windows y Linux.
