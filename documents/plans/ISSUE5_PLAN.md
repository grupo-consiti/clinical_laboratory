# Plan de Actividades: Issue #5 - Catálogo de Análisis Clínicos

## TODO

- [x] **Extender el Modelo de Productos (`product.template`):**
    - [x] Crear `lims_management/models/product.py`.
    - [x] Heredar de `product.template`.
    - [x] Añadir campo booleano `is_analysis`.
    - [x] Añadir campo de selección `analysis_type`.
    - [x] Añadir campo de texto `technical_specifications`.
    - [x] Crear campo `value_range` (One2many) que enlace al nuevo modelo `lims.analysis.range`.

- [x] **Crear el Modelo para Rangos de Referencia (`lims.analysis.range`):**
    - [x] Crear `lims_management/models/analysis_range.py`.
    - [x] Definir campos: `analysis_id` (Many2one), `gender`, `age_min`, `age_max`, `min_value`, `max_value`, `unit_of_measure`.

- [x] **Definir Permisos de Seguridad:**
    - [x] Modificar `lims_management/security/ir.model.access.csv`.
    - [x] Añadir permisos para el modelo `lims.analysis.range`.

- [x] **Crear las Vistas para el Catálogo de Análisis:**
    - [x] Crear `lims_management/views/analysis_views.xml`.
    - [x] Crear vista de lista/Kanban para análisis clínicos.
    - [x] Heredar de la vista de formulario de productos para añadir la pestaña "Configuración de Análisis".
    - [x] Mostrar campos condicionalmente (`is_analysis = True`).
    - [x] Crear una vista de árbol independiente para los rangos de referencia (`lims.analysis.range`).
    - [x] En la vista de formulario del producto, referenciar la nueva vista de árbol para el campo `value_range_ids`.

- [x] **Crear el Menú "Catálogo de Análisis":**
    - [x] Modificar `lims_management/views/menus.xml`.
    - [x] Crear una nueva acción de ventana (`ir.actions.act_window`).
    - [x] Crear un `menuitem` para "Catálogo de Análisis".

- [x] **Actualizar el Manifiesto (`__manifest__.py`):**
    - [x] Añadir los nuevos modelos al `__init__.py` de la carpeta `models`.
    - [x] Añadir el nuevo archivo de vistas a la lista `data` en `__manifest__.py`.

- [x] **Verificación Final:**
    - [x] Reiniciar la instancia de Odoo (`docker-compose down -v` y `docker-compose up -d`).
    - [x] Revisar logs de `odoo_init`.
    - [x] Verificar la funcionalidad en la interfaz de Odoo.
