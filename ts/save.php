<?php
http_response_code(410);
header('Content-Type: text/plain; charset=utf-8');
echo 'Historical registration endpoint retired. Use home.html for the synthetic demo.';
