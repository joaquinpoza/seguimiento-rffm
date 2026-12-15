# 🌐 Guía rápida para publicar el portal web y activar la actualización automática

Este proyecto ya está preparado con **dos versiones separadas**:
- **`index.html` (Versión Pública)**: Todos los niños y niñas se muestran exactamente igual. Es la única que se sube a GitHub y se publica en la web para que la vean los padres.
- **`seguimiento_rffm.html` (Versión Privada Local)**: Incluye el seguimiento detallado de minutos de Pablo Poza. Está protegida por `.gitignore` para que **nunca** se suba a GitHub ni a internet.

---

## 🚀 Cómo publicarlo en 3 pasos (2 minutos)

### 1. Crea un repositorio nuevo en GitHub
1. Entra en [github.com/new](https://github.com/new).
2. Ponle un nombre, por ejemplo: `seguimiento-rffm` (déjalo en **Public** para usar GitHub Pages gratis, sin marcar *Add a README*).
3. Pulsa **Create repository**.

### 2. Sube el proyecto desde tu Terminal
Abre la aplicación **Terminal** en tu Mac y ejecuta estos comandos (sustituyendo `<TU_USUARIO>` por tu nombre de usuario de GitHub):

```bash
cd "/Users/jpozazamarron/Documents/Personal/Seguimiento Futbol (Periso y Adarve)"
git branch -M main
git remote add origin https://github.com/<TU_USUARIO>/seguimiento-rffm.git
git push -u origin main
```

### 3. Activa la web pública (GitHub Pages)
1. En tu repositorio de GitHub, ve arriba a **Settings** ➔ menú izquierdo **Pages**.
2. En **Source**, elige **Deploy from a branch**.
3. En **Branch**, selecciona **`main`** y carpeta **`/ (root)`**, y pulsa **Save**.
4. En ~1 minuto aparecerá arriba tu enlace público, por ejemplo:
   **`https://<TU_USUARIO>.github.io/seguimiento-rffm/`**

¡Ese es el enlace que puedes enviar por WhatsApp a los padres! No necesitan cuenta de GitHub ni contraseña.

---

## 🤖 Actualización automática todos los lunes
- El archivo `.github/workflows/update-rffm.yml` ya está configurado para ejecutarse **todos los lunes a las 08:00 h** (07:00 UTC) automáticamente en los servidores de GitHub.
- También puedes forzar una actualización manual en cualquier momento entrando en la pestaña **Actions** de tu repositorio ➔ **Actualizar Portal RFFM (Lunes 08:00)** ➔ **Run workflow**.
- En local, cuando quieras actualizar tu **versión privada** (`seguimiento_rffm.html`) en tu Mac, simplemente ejecuta:
  ```bash
  python3 scripts/update_portal.py
  ```
