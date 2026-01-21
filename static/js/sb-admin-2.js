// SB Admin 2 Custom JavaScript
$(document).ready(function() {
    // Toggle sidebar
    $("#sidebarToggle").on("click", function(e) {
        e.preventDefault();
        $("body").toggleClass("sidebar-toggled");
        $(".sidebar").toggleClass("toggled");
    });

    // Close any open menu accordions when window is resized below 768px
    $(window).resize(function() {
        if ($(window).width() < 768) {
            $(".sidebar").addClass("toggled");
        }
    });

    // Prevent the content wrapper from scrolling when the fixed side navigation is hovered
    $("body.fixed-nav .sidebar").on("mousewheel DOMMouseScroll", function(e) {
        var e0 = e.originalEvent,
            delta = e0.wheelDelta || -e0.detail;
        this.scrollTop += (delta < 0 ? 1 : -1) * 30;
        e.preventDefault();
    });

    // Scroll to top button appear
    $(document).on("scroll", function() {
        var scrollDistance = $(this).scrollTop();
        if (scrollDistance > 100) {
            $(".scroll-to-top").fadeIn();
        } else {
            $(".scroll-to-top").fadeOut();
        }
    });

    // Smooth scrolling using jQuery easing
    $(document).on("click", "a.scroll-to-top", function(e) {
        var target = $(this.getAttribute("href"));
        if (target.length) {
            e.preventDefault();
            $("html, body").stop().animate({
                scrollTop: target.offset().top
            }, 1000, "easeInOutExpo");
        }
    });

    // Initialize tooltips
    $("[data-toggle=\"tooltip\"]").tooltip();

    // Initialize popovers
    $("[data-toggle=\"popover\"]").popover();

    // Add active class to current page in sidebar
    var currentPage = window.location.pathname;
    $(".sidebar .nav-link").each(function() {
        var link = $(this).attr("href");
        if (link && currentPage.includes(link.replace("/", ""))) {
            $(this).addClass("active");
        }
    });

    // Auto-hide alerts after 5 seconds
    setTimeout(function() {
        $(".alert").fadeOut("slow");
    }, 5000);

    // Confirm delete actions
    $(".btn-danger").on("click", function(e) {
        if (!confirm("��Est��s seguro de que quieres eliminar este elemento?")) {
            e.preventDefault();
        }
    });

    // Form validation
    $("form").on("submit", function(e) {
        var isValid = true;
        $(this).find("input[required], select[required], textarea[required]").each(function() {
            if (!$(this).val()) {
                $(this).addClass("is-invalid");
                isValid = false;
            } else {
                $(this).removeClass("is-invalid");
            }
        });
        
        if (!isValid) {
            e.preventDefault();
            alert("Por favor completa todos los campos requeridos.");
        }
    });

    // Remove validation classes on input
    $("input, select, textarea").on("input change", function() {
        $(this).removeClass("is-invalid");
    });
});
