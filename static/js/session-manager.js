// session-manager.js - Manejo automático de sesiones
class SessionManager {
    constructor() {
        this.warningShown = false;
        this.checkInterval = null;
        this.warningModal = null;
        this.init();
    }

    init() {
        // Verificar sesión cada minuto
        this.checkInterval = setInterval(() => {
            this.checkSession();
        }, 60000); // 60 segundos

        // Crear modal de advertencia
        this.createWarningModal();
        
        // Extender sesión en actividad del usuario
        this.setupActivityListeners();
    }

    async checkSession() {
        try {
            const response = await fetch("/api/session-status");
            if (!response.ok) {
                this.handleSessionExpired();
                return;
            }

            const data = await response.json();
            const remainingMinutes = data.remaining_minutes;

            // Mostrar advertencia si quedan 5 minutos o menos
            if (remainingMinutes <= 5 && remainingMinutes > 0 && !this.warningShown) {
                this.showWarning(remainingMinutes);
            } else if (remainingMinutes <= 0) {
                this.handleSessionExpired();
            }
        } catch (error) {
            console.error("Error checking session:", error);
            // En caso de error, asumir que la sesión expiró
            this.handleSessionExpired();
        }
    }

    createWarningModal() {
        // Crear modal de advertencia de sesión
        const modalHtml = `
            <div class="modal fade" id="sessionWarningModal" tabindex="-1" role="dialog" aria-hidden="true">
                <div class="modal-dialog" role="document">
                    <div class="modal-content">
                        <div class="modal-header bg-warning text-white">
                            <h5 class="modal-title">
                                <i class="fas fa-exclamation-triangle"></i> 
                                Sesi��n por Expirar
                            </h5>
                        </div>
                        <div class="modal-body">
                            <p>Tu sesi��n expirar�� en <span id="countdown"></span> minuto(s).</p>
                            <p>��Deseas extender tu sesi��n?</p>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" id="logoutNow">
                                Cerrar Sesi��n
                            </button>
                            <button type="button" class="btn btn-primary" id="extendSession">
                                Extender Sesi��n
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;

        // Agregar modal al DOM
        document.body.insertAdjacentHTML("beforeend", modalHtml);
        
        // Configurar eventos
        document.getElementById("extendSession").addEventListener("click", () => {
            this.extendSession();
        });
        
        document.getElementById("logoutNow").addEventListener("click", () => {
            this.logout();
        });
    }

    showWarning(remainingMinutes) {
        this.warningShown = true;
        document.getElementById("countdown").textContent = remainingMinutes;
        
        // Mostrar modal usando Bootstrap
        const modalElement = document.getElementById("sessionWarningModal");
        if (typeof bootstrap !== "undefined") {
            this.warningModal = new bootstrap.Modal(modalElement);
            this.warningModal.show();
        } else if (typeof jQuery !== "undefined") {
            jQuery(modalElement).modal("show");
        }
    }

    async extendSession() {
        try {
            const response = await fetch("/api/extend-session", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                }
            });

            if (response.ok) {
                this.warningShown = false;
                
                // Cerrar modal
                const modalElement = document.getElementById("sessionWarningModal");
                if (this.warningModal) {
                    this.warningModal.hide();
                } else if (typeof jQuery !== "undefined") {
                    jQuery(modalElement).modal("hide");
                }
                
                // Mostrar mensaje de confirmaci��n
                this.showToast("Sesi��n extendida exitosamente", "success");
            } else {
                this.handleSessionExpired();
            }
        } catch (error) {
            console.error("Error extending session:", error);
            this.handleSessionExpired();
        }
    }

    handleSessionExpired() {
        // Limpiar interval
        if (this.checkInterval) {
            clearInterval(this.checkInterval);
        }

        // Mostrar mensaje y redireccionar
        this.showToast("Tu sesi��n ha expirado. Ser��s redirigido al login.", "warning");
        
        setTimeout(() => {
            window.location.href = "/logout";
        }, 2000);
    }

    logout() {
        window.location.href = "/logout";
    }

    setupActivityListeners() {
        // Eventos que indican actividad del usuario
        const events = ["mousedown", "mousemove", "keypress", "scroll", "touchstart", "click"];
        
        let lastActivity = Date.now();
        
        events.forEach(event => {
            document.addEventListener(event, () => {
                const now = Date.now();
                // Solo extender si han pasado m��s de 5 minutos desde la ��ltima extensi��n
                if (now - lastActivity > 300000) { // 5 minutos
                    lastActivity = now;
                    this.extendSessionSilently();
                }
            }, true);
        });
    }

    async extendSessionSilently() {
        try {
            await fetch("/api/extend-session", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                }
            });
        } catch (error) {
            console.error("Error extending session silently:", error);
        }
    }

    showToast(message, type = "info") {
        // Crear toast notification
        const bgClass = type === "success" ? "success" : type === "warning" ? "warning" : "info";
        const toastHtml = `
            <div class="toast align-items-center text-white bg-${bgClass} border-0" role="alert" aria-live="assertive" aria-atomic="true">
                <div class="d-flex">
                    <div class="toast-body">
                        ${message}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        `;

        // Crear contenedor de toasts si no existe
        let toastContainer = document.getElementById("toast-container");
        if (!toastContainer) {
            toastContainer = document.createElement("div");
            toastContainer.id = "toast-container";
            toastContainer.className = "toast-container position-fixed bottom-0 end-0 p-3";
            toastContainer.style.zIndex = "11";
            document.body.appendChild(toastContainer);
        }

        // Agregar toast
        toastContainer.insertAdjacentHTML("beforeend", toastHtml);
        
        // Mostrar toast
        const toastElement = toastContainer.lastElementChild;
        if (typeof bootstrap !== "undefined") {
            const toast = new bootstrap.Toast(toastElement);
            toast.show();
        }
        
        // Remover despu��s de 5 segundos
        setTimeout(() => {
            if (toastElement && toastElement.parentNode) {
                toastElement.remove();
            }
        }, 5000);
    }
}

// Inicializar cuando el DOM est�� listo
document.addEventListener("DOMContentLoaded", () => {
    // Solo inicializar si el usuario est�� logueado
    if (document.body.dataset.userLoggedIn === "true") {
        new SessionManager();
    }
});
