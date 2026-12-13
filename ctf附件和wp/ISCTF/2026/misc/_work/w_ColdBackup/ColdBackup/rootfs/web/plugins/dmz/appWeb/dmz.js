// JavaScript Document
(function($){
    'use strict';

    var gDmzIp = '';

    ready(callAjax({'method' : 'get', 'firewall' : {'name' : 'dmz'}}), dmzInitCallback);

    /*
     * function: 打开或关闭DMZ功能
     * input   : null
     * return  : null
     */
    function changeDmzSwitch() {
        if ($('#dmz_switcher').val() === 'on') {
            $('#dmz_ipaddr_div').removeClass('hidden');
            $('#link_button_div').removeClass('hidden');
            if (gDmzIp !== '') {
                $('#dmz_ipaddr').val(gDmzIp);
            }
        } else {
            $('#dmz_ipaddr_div').addClass('hidden');
            $('#link_button_div').addClass('hidden');
        }
    }

    /*
     * function: 初始化DMZ数据的回调函数
     * input   : ajax调用返回值
     * return  : null
     */
    function dmzInitCallback(result) {
        if(result.error_code !== 0) {
            dialog({'content' : l('error' + result.error_code), 'close' : true});
            return;
        }

        var dmz_switcher = result.firewall.dmz.enable;
        gDmzIp = result.firewall.dmz.dest_ip;
        if(dmz_switcher === '1') {
            // open dmz switch
            $('#dmz_switcher').val('on');
            $('#dmz_switcher').slider('refresh');
        } else {
            // close dmz switch
            $('#dmz_switcher').val('off');
            $('#dmz_switcher').slider('refresh');
        }
        changeDmzSwitch();
    }

    /*
     * function: 保存DMZ数据的回调函数
     * input   : ajax调用返回值
     * return  : null
     */
    function dmzSaveCallback(result) {
        if(result.error_code === 0) {
            //exit dmz
            quit();
        } else {
            dialog({'content' : l('error' + result.error_code), 'close' : true});
        }
    }

    /*
     * function: 进入应用时，初始化DMZ数据
     * input   : null
     * return  : null
     */
    function dmzInitData() {
        var data = {'method' : 'get', 'firewall' : {'name' : 'dmz'}};
        callAjax(data, dmzInitCallback);
    }

    /*
     * function: 点击保存按钮,保存设置DMZ数据
     * input   : null
     * return  : null
     */
    function clickDmzSave() {
        var dmz_switch = $('#dmz_switcher').val();
        var data;
        if (dmz_switch === 'off') {
            data = {'method' : 'set', 'firewall' : {'dmz' : {'enable': '0'}}};
            callAjax(data, dmzSaveCallback);
        } else {
            gDmzIp = $('#dmz_ipaddr').val();
            if(gDmzIp !== '') {
                if (is_valid_ip(gDmzIp) === true) {
                    data = {'method' : 'set', 'firewall' : {'dmz' : {'enable' : '1', 'dest_ip' : gDmzIp}}};
                    callAjax(data, dmzSaveCallback);
                } else {
                    dialog({'content' : l('error' + is_valid_ip(gDmzIp)), 'close' : true});
                }
            } else {
                // 提示用户输入IP地址
                dialog({'content' : l('enter_ip_text'), 'close' : true});
            }
        }
    }

    function clickLinkDev(id) {
        var text = $('#' + id + '_ipmac').text();
        var ip = text.substring(0, text.indexOf('/'));
        $('#dmz_ipaddr').val(ip);
        $.mobile.changePage('#dmz_main_page');
    }

    /*
     * function: 获取已连设备列表
     * input   : null
     * return  : null
     */
    function getLinkDevList() {
        var data = {'method' : 'get', 'hosts_info' : {'table' : 'host_info'}};
        callAjax(data, getLinkDevListCallback);
    }

    /*
     * function: 获取已连设备列表的回调函数
     * input   : null
     * return  : null
     */
    function getLinkDevListCallback(result) {
        if (result.error_code !== 0) {
            dialog({'content' : l('error' + result.error_code), 'close' : true});
            return;
        }

        // 获取当前路由器中所有interface的MAC地址,来判断当前管理设备
        var data = {'method' : 'get', 'network' : {'name' : 'iface_mac'}};
        var ifaceMac;
        callAjax(data, function(res){
            if (res.error_code !== 0) {
                dialog({'content' : l('error' + res.error_code), 'close' : true});
                return;
            }
            ifaceMac = res.network.iface_mac.host;

            var i = 0;
            var hostname, mac, ip, inputIp;
            var is_host, checked;
            var link_devs = result.hosts_info.host_info;
            var dev_num = link_devs.length;
            var user = {};
            user.device_user = [];
            inputIp = $('#dmz_ipaddr').val();

            $('#dmz_linkdev_list').empty();
            for(i; i<dev_num; i++) {
                for (var key in link_devs[i]) {
                    hostname = link_devs[i][key]['hostname'];
                    mac = link_devs[i][key]['mac'];
                    ip = link_devs[i][key]['ip'];

                    checked = ip ===  inputIp ? true : false;
                    is_host = mac === ifaceMac ? true : false;
                    hostname = decodeURIComponent(hostname);
                    hostname = (hostname === '' ? l('anonymity_hostname') : hostname);

                    user.device_user[i] = {'id':key, 'name':hostname, 'ip':ip, 'mac':mac, 'is_host' : is_host, 'checked':checked};
                }
            }
            $('#dmz_linkdev_list').render('dmz_linkdev_list_template', user).trigger('create');
            $('input[name="dev_list"]').click(function() {
                clickLinkDev($(this).attr('id'));
            });
            $.mobile.changePage('#dmz_linkdev_page');
        });
    }

    // bind event
    $(function() {
        $('#dmz_save').click(function(){
            clickDmzSave();
        });

        $('#dmz_switcher').change(function(){
            changeDmzSwitch();
        });

        $('#choose_linkdev_button').click(function() {
            getLinkDevList();
        });

        $('#dmz_linkdev_back').click(function() {
            $.mobile.changePage('#dmz_main_page');
        });
    });
})(jQuery);
