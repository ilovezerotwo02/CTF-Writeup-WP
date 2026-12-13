<?php
// PTer：用拿到的 admin auth_key 自签 c_secure_pass
$key  = "<admin_auth_key>";
$data = json_encode(array("user_id" => "1", "expires" => 1992307586));
$sig  = hash_hmac('sha256', $data, $key);
echo base64_encode($data . "." . $sig) . PHP_EOL;
