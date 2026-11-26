document.addEventListener('DOMContentLoaded', () => {

    const sidebar = document.getElementById('sidebar');
    const menu = document.getElementById('menu-toggle');

    if (sidebar && menu) {

        menu.addEventListener('click', () => {

            const open = sidebar.classList.toggle('open');

            menu.setAttribute(
                'aria-expanded',
                String(open)
            );

        });

        document.addEventListener('click', event => {

            if (
                sidebar.classList.contains('open') &&
                !sidebar.contains(event.target) &&
                !menu.contains(event.target)
            ) {

                sidebar.classList.remove('open');

                menu.setAttribute('aria-expanded', 'false');

            }

        });

        document.addEventListener('keydown', event => {

            if (event.key === 'Escape') {

                sidebar.classList.remove('open');

                menu.setAttribute('aria-expanded', 'false');

            }

        });

    }

    const canvas = document.getElementById('sales-chart');
    const source = document.getElementById('sales-data');

    if (!canvas || !source) return;

    const data = JSON.parse(source.textContent);

    function drawChart() {

        const width = canvas.clientWidth;
        const height = canvas.clientHeight;

        if (!width || !height) return;

        const ratio = window.devicePixelRatio || 1;

        canvas.width = width * ratio;
        canvas.height = height * ratio;

        const ctx = canvas.getContext('2d');

        ctx.scale(ratio, ratio);

        const padding = {
            left:65,
            right:15,
            top:20,
            bottom:35
        };

        const plotWidth = width - padding.left - padding.right;
        const plotHeight = height - padding.top - padding.bottom;

        const maxValue = Math.max(
            100,
            ...data.map(item => Number(item.value))
        );

        ctx.clearRect(0, 0, width, height);

        ctx.font = '10px Arial';

        for (let i = 0; i <= 4; i++) {

            const y = padding.top + plotHeight * i / 4;

            ctx.strokeStyle = '#e8ebf0';

            ctx.beginPath();
            ctx.moveTo(padding.left, y);
            ctx.lineTo(width - padding.right, y);
            ctx.stroke();

            ctx.fillStyle = '#818796';
            ctx.textAlign = 'right';

            const value = maxValue * (1 - i / 4);

            ctx.fillText(
                '₹' + Math.round(value).toLocaleString('en-IN'),
                padding.left - 8,
                y + 3
            );

        }

        const points = data.map((item, index) => ({

            x: padding.left +
                plotWidth * index / Math.max(data.length - 1, 1),

            y: padding.top + plotHeight -
                plotHeight * Number(item.value) / maxValue

        }));

        if (!points.length) return;

        const gradient = ctx.createLinearGradient(
            0, padding.top, 0, height
        );

        gradient.addColorStop(0, 'rgba(184,135,112,0.30)');
        gradient.addColorStop(1, 'rgba(184,135,112,0.02)');

        ctx.beginPath();

        points.forEach((point, index) => {

            if (index === 0) ctx.moveTo(point.x, point.y);
            else ctx.lineTo(point.x, point.y);

        });

        ctx.lineTo(
            points[points.length - 1].x,
            padding.top + plotHeight
        );

        ctx.lineTo(
            points[0].x,
            padding.top + plotHeight
        );

        ctx.closePath();

        ctx.fillStyle = gradient;
        ctx.fill();

        ctx.beginPath();

        points.forEach((point, index) => {

            if (index === 0) ctx.moveTo(point.x, point.y);
            else ctx.lineTo(point.x, point.y);

        });

        ctx.strokeStyle = '#b88770';
        ctx.lineWidth = 2.5;
        ctx.stroke();

        ctx.textAlign = 'center';
        ctx.fillStyle = '#818796';

        const interval = width < 500 ? 7 : 5;

        data.forEach((item, index) => {

            if (index % interval === 0) {

                ctx.fillText(
                    item.label,
                    points[index].x,
                    height - 12
                );

            }

        });

    }

    drawChart();

    window.addEventListener('resize', drawChart);

});
