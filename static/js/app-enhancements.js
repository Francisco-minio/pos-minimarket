/**
 * SISTEMA POS - MEJORAS DE EXPERIENCIA DE USUARIO
 * Funcionalidades adicionales para mejorar la UX
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // ========================================
    // ANIMACIONES DE ENTRADA
    // ========================================
    
    // Animar tarjetas al cargar
    const cards = document.querySelectorAll('.card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            card.style.transition = 'all 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 50);
    });
    
    // ========================================
    // TOOLTIPS AUTOMÁTICOS
    // ========================================
    
    // Inicializar tooltips en todos los elementos con title
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[title]'));
    tooltipTriggerList.forEach(function(tooltipTriggerEl) {
        // Solo si no tiene ya un tooltip de Bootstrap
        if (!tooltipTriggerEl.hasAttribute('data-bs-toggle')) {
            tooltipTriggerEl.setAttribute('data-bs-toggle', 'tooltip');
            tooltipTriggerEl.setAttribute('data-bs-placement', 'top');
            new bootstrap.Tooltip(tooltipTriggerEl);
        }
    });
    
    // ========================================
    // EFECTOS EN TABLAS
    // ========================================
    
    // Destacar fila al hacer click
    const tableRows = document.querySelectorAll('.table tbody tr');
    tableRows.forEach(row => {
        row.addEventListener('click', function() {
            // Remover clase de todas las filas
            tableRows.forEach(r => r.classList.remove('table-active'));
            // Agregar clase a la fila clickeada
            this.classList.add('table-active');
        });
    });
    
    // ========================================
    // NÚMEROS CON FORMATO
    // ========================================
    
    // Formatear números con separadores de miles
    function formatNumber(num) {
        return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
    }
    
    // Aplicar formato a elementos con clase .format-number
    document.querySelectorAll('.format-number').forEach(element => {
        const number = parseFloat(element.textContent.replace(/[^0-9.-]/g, ''));
        if (!isNaN(number)) {
            element.textContent = formatNumber(number);
        }
    });
    
    // ========================================
    // AUTO-GUARDAR FORMULARIOS (DRAFT)
    // ========================================
    
    // Guardar automáticamente en localStorage
    const autoSaveForms = document.querySelectorAll('[data-autosave]');
    autoSaveForms.forEach(form => {
        const formId = form.id || 'autosave-form';
        
        // Cargar datos guardados
        const savedData = localStorage.getItem(`form-draft-${formId}`);
        if (savedData) {
            try {
                const data = JSON.parse(savedData);
                Object.keys(data).forEach(key => {
                    const input = form.querySelector(`[name="${key}"]`);
                    if (input && input.type !== 'password') {
                        input.value = data[key];
                    }
                });
            } catch (e) {
                console.error('Error al cargar draft:', e);
            }
        }
        
        // Guardar cambios
        const inputs = form.querySelectorAll('input, textarea, select');
        inputs.forEach(input => {
            input.addEventListener('input', debounce(() => {
                const formData = {};
                inputs.forEach(i => {
                    if (i.name && i.type !== 'password') {
                        formData[i.name] = i.value;
                    }
                });
                localStorage.setItem(`form-draft-${formId}`, JSON.stringify(formData));
            }, 1000));
        });
        
        // Limpiar draft al enviar
        form.addEventListener('submit', () => {
            localStorage.removeItem(`form-draft-${formId}`);
        });
    });
    
    // ========================================
    // LOADING OVERLAY
    // ========================================
    
    window.showLoading = function(message = 'Cargando...') {
        const overlay = document.createElement('div');
        overlay.id = 'loading-overlay';
        overlay.className = 'loading-overlay';
        overlay.innerHTML = `
            <div style="text-align: center;">
                <div class="spinner"></div>
                <p style="color: white; margin-top: 1rem; font-weight: 600;">${message}</p>
            </div>
        `;
        document.body.appendChild(overlay);
    };
    
    window.hideLoading = function() {
        const overlay = document.getElementById('loading-overlay');
        if (overlay) {
            overlay.remove();
        }
    };
    
    // ========================================
    // CONFIRMACIÓN DE SALIDA
    // ========================================
    
    // Advertir si hay cambios sin guardar en formularios
    let formChanged = false;
    document.querySelectorAll('form').forEach(form => {
        form.addEventListener('input', () => {
            formChanged = true;
        });
        
        form.addEventListener('submit', () => {
            formChanged = false;
        });
    });
    
    window.addEventListener('beforeunload', (e) => {
        if (formChanged) {
            e.preventDefault();
            e.returnValue = '';
        }
    });
    
    // ========================================
    // ANIMACIÓN DE NÚMEROS (COUNT UP)
    // ========================================
    
    function animateValue(element, start, end, duration) {
        const range = end - start;
        const increment = range / (duration / 16); // 60fps
        let current = start;
        
        const timer = setInterval(() => {
            current += increment;
            if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
                current = end;
                clearInterval(timer);
            }
            element.textContent = Math.floor(current).toLocaleString();
        }, 16);
    }
    
    // Aplicar animación a elementos con clase .animate-number
    document.querySelectorAll('.animate-number').forEach(element => {
        const value = parseFloat(element.textContent.replace(/[^0-9.-]/g, ''));
        if (!isNaN(value)) {
            animateValue(element, 0, value, 1000);
        }
    });
    
    // ========================================
    // BÚSQUEDA EN TABLAS
    // ========================================
    
    // Agregar funcionalidad de búsqueda rápida en tablas
    const searchInputs = document.querySelectorAll('[data-table-search]');
    searchInputs.forEach(input => {
        const tableId = input.getAttribute('data-table-search');
        const table = document.getElementById(tableId);
        
        if (table) {
            input.addEventListener('input', debounce(function() {
                const searchTerm = this.value.toLowerCase();
                const rows = table.querySelectorAll('tbody tr');
                
                rows.forEach(row => {
                    const text = row.textContent.toLowerCase();
                    row.style.display = text.includes(searchTerm) ? '' : 'none';
                });
            }, 300));
        }
    });
    
    // ========================================
    // COPIAR AL PORTAPAPELES
    // ========================================
    
    window.copyToClipboard = function(text, element) {
        navigator.clipboard.writeText(text).then(() => {
            // Feedback visual
            if (element) {
                const originalHTML = element.innerHTML;
                element.innerHTML = '<i class="fas fa-check"></i> Copiado';
                element.classList.add('btn-success');
                
                setTimeout(() => {
                    element.innerHTML = originalHTML;
                    element.classList.remove('btn-success');
                }, 2000);
            }
            
            showToast('Copiado al portapapeles', 'success');
        }).catch(err => {
            console.error('Error al copiar:', err);
            alertError('No se pudo copiar al portapapeles');
        });
    };
    
    // ========================================
    // VALIDACIÓN DE FORMULARIOS
    // ========================================
    
    // Agregar validación visual a formularios
    const forms = document.querySelectorAll('form[data-validate]');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
                
                // Mostrar primer campo inválido
                const firstInvalid = form.querySelector(':invalid');
                if (firstInvalid) {
                    firstInvalid.focus();
                    alertWarning('Por favor completa todos los campos requeridos', 'Formulario Incompleto');
                }
            }
            form.classList.add('was-validated');
        });
    });
    
    // ========================================
    // SCROLL SUAVE
    // ========================================
    
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            if (href !== '#') {
                e.preventDefault();
                const target = document.querySelector(href);
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            }
        });
    });
    
    // ========================================
    // ACTUALIZACIÓN AUTOMÁTICA DE HORA
    // ========================================
    
    function updateClock() {
        const clockElements = document.querySelectorAll('.live-clock');
        clockElements.forEach(element => {
            const now = new Date();
            const timeString = now.toLocaleTimeString('es-ES');
            const dateString = now.toLocaleDateString('es-ES', {
                weekday: 'long',
                year: 'numeric',
                month: 'long',
                day: 'numeric'
            });
            element.textContent = `${timeString} - ${dateString}`;
        });
    }
    
    // Actualizar cada segundo
    setInterval(updateClock, 1000);
    updateClock();
    
    // ========================================
    // FUNCIÓN DEBOUNCE UTILITY
    // ========================================
    
    function debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
    
    // ========================================
    // PREVENIR DOBLE SUBMIT
    // ========================================
    
    document.querySelectorAll('form').forEach(form => {
        form.addEventListener('submit', function() {
            const submitBtn = this.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Procesando...';
                
                // Re-habilitar después de 5 segundos (por si hay error)
                setTimeout(() => {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = submitBtn.getAttribute('data-original-text') || 'Enviar';
                }, 5000);
            }
        });
    });
    
    // ========================================
    // FOCUS AUTOMÁTICO
    // ========================================
    
    // Auto-focus en primer input visible de modales
    document.querySelectorAll('.modal').forEach(modal => {
        modal.addEventListener('shown.bs.modal', function() {
            const firstInput = this.querySelector('input:not([type="hidden"]), textarea, select');
            if (firstInput) {
                firstInput.focus();
            }
        });
    });
    
    // ========================================
    // DETECCIÓN DE MODO OSCURO
    // ========================================
    
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
        // El usuario prefiere modo oscuro
        // Aquí se puede agregar lógica para modo oscuro si se desea implementar
        console.log('Modo oscuro detectado');
    }
    
    // ========================================
    // FEEDBACK DE RED
    // ========================================
    
    window.addEventListener('online', () => {
        showToast('Conexión restaurada', 'success');
    });
    
    window.addEventListener('offline', () => {
        alertWarning('Sin conexión a Internet', 'Conexión Perdida');
    });
    
});

/**
 * Función para imprimir contenido específico
 */
window.printElement = function(elementId) {
    const element = document.getElementById(elementId);
    if (!element) {
        alertError('Elemento no encontrado');
        return;
    }
    
    const printWindow = window.open('', '', 'height=600,width=800');
    printWindow.document.write('<html><head><title>Imprimir</title>');
    printWindow.document.write('<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">');
    printWindow.document.write('<style>body { padding: 20px; } @media print { .no-print { display: none; } }</style>');
    printWindow.document.write('</head><body>');
    printWindow.document.write(element.innerHTML);
    printWindow.document.write('</body></html>');
    printWindow.document.close();
    
    setTimeout(() => {
        printWindow.print();
        printWindow.close();
    }, 250);
};

/**
 * Función para exportar tabla a CSV
 */
window.exportTableToCSV = function(tableId, filename = 'export.csv') {
    const table = document.getElementById(tableId);
    if (!table) {
        alertError('Tabla no encontrada');
        return;
    }
    
    const rows = table.querySelectorAll('tr');
    const csv = [];
    
    rows.forEach(row => {
        const cols = row.querySelectorAll('td, th');
        const csvRow = [];
        cols.forEach(col => {
            csvRow.push('"' + col.textContent.trim().replace(/"/g, '""') + '"');
        });
        csv.push(csvRow.join(','));
    });
    
    const csvContent = csv.join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    
    if (link.download !== undefined) {
        const url = URL.createObjectURL(blob);
        link.setAttribute('href', url);
        link.setAttribute('download', filename);
        link.style.visibility = 'hidden';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        
        showToast('Archivo exportado exitosamente', 'success');
    }
};

console.log('✅ Sistema POS - Mejoras de UX cargadas correctamente');

