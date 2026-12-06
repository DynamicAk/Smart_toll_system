<?php
http_response_code(410);
header('Content-Type: text/plain; charset=utf-8');
echo 'Historical payment endpoint retired. No real wallet operations are supported.';
