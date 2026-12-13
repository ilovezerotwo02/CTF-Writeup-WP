//javascript document
(function($){
    'use strict';

    //global variable
    var gBindDevIpArray = []; // bind devices ip
    var gBindDevIndexArray = []; // bind devices name that is 'user_bind_x'
    var gSavedIpMacItemsArray = []; // bound devices
    var gPreAdded = {'ip':'', 'mac':''}; // prevent same item can save many times
    var gPreMod = {'ip':'', 'mac':''}; // prevent same item can save many times
    var gModifyId = '';
    var epTypes = {
        inet: "0",  // 0为有线
        wirelessH: "1", // 1为无线主人
        wirelessG: "2", // 2为无线访客人
        block: "1", // 1为已禁用
        unBlock: "0" // 0为允许连接
    };

    ready(callAjax({'method' : 'get', 'function': {'name':'new_module_spec'}, 'ip_mac_bind' : {'table' : 'user_bind'}}), ipmacInitDataCallback);

    /*
     * function: 获取 ip-mac 条目对象在数组中的索引
     * input   : 已保存条目数组，新添加/修改的条目
     * return  : 存在则返回条目在数组中的索引，否则返回 -1
     */
    function getIndex(objArr, obj) {
        for (var i = 0, len = objArr.length; i < len; i++) {
            /* 修改 ip-mac 绑定条目时, 检查该条目是否已存在, 要跳过它自身 */
            if (objArr[i].isSelf) {
                continue;
            }

            if (obj.ip && obj.ip === objArr[i].ip ||
                obj.mac && obj.mac === objArr[i].mac) {
                return i;
            }
        }
        return -1;
    }

    /*
     * function: 获取绑定设备列表并返回主页面
     * input   : null
     * return  : null
     */
    function returnToMainPage() {
        ipmacInitData();
        $.mobile.changePage('#ipmac_main_page');
    }

    /*
     * function: 添加绑定设备信息到列表中
     * input   : host_name - 设备名称
     *           ip        - 设备IP地址
     *           mac       - 设备MAC地址
     * return  : null
     */
    function appendBindDevList(hostName, ip, mac, key) {
        hostName = decodeURIComponent(hostName);
        var devName = hostName === '' ? l('anonymity_hostname') : hostName;
        var user = {'bindId' : key, 'name' : devName, 'ip' : ip, 'mac' : mac};
        $('#ipmac_bind_list').render('ipmac_bind_list_template', user).trigger('create');

        $('#' + key).click(function() {
            modifyBindDevInfo(key);
        });

        $('#' + key + '_img').click(function() {
            confirmDeleteDev(key, ip);
        });
    }

    /*
     * function: 进入应用时，获取ip和mac绑定列表的回调函数
     * input   : result - ajax调用返回值
     * return  : null
     */
    function ipmacInitDataCallback(result) {
        if (result.error_code !== 0) {
            dialog({'content' : l('error' + result.error_code), 'close' : true});
            return;
        }

        var hostnameMaxLen;
        var moduleSpec = result.function.new_module_spec;
        hostnameMaxLen = moduleSpec.hostname_max_len || 31;
        $('#add_dev_name').attr('maxlength', hostnameMaxLen);
        $('#modify_dev_name').attr('maxlength', hostnameMaxLen);

        var hostName, ip, mac, devNums;
        var bindDev;
        var i = 0;
        bindDev = result.ip_mac_bind.user_bind;
        devNums = bindDev.length;
        gSavedIpMacItemsArray = [];
        if (devNums > 0) {
            $('#ipmac_bind_list').removeClass('hidden');
            $('#blank_div').removeClass('hidden');
            $('#ipmac_bind_list').empty();
            gBindDevIndexArray = []; // empty array
            gBindDevIpArray = [];
            for(i; i<devNums; i++) {
                for(var key in bindDev[i]) {
                    gBindDevIndexArray.push(key);
                    hostName = bindDev[i][key]['hostname'];
                    ip = bindDev[i][key]['ip'];
                    mac = bindDev[i][key]['mac'];
                    gBindDevIpArray.push(ip);
                    gSavedIpMacItemsArray.push({'ip':ip, 'mac':mac});
                    appendBindDevList(hostName, ip, mac, key);
                }
            }
        } else {
            $('#ipmac_bind_list').addClass('hidden');
            $('#blank_div').addClass('hidden');
        }

    }

    /*
     * function: 进入应用时，获取ip和mac绑定列表
     * input   : null
     * return  : null
     */
    function ipmacInitData() {
        var data = {'method' : 'get', 'ip_mac_bind' : {'table' : 'user_bind'}};
        callAjax(data, ipmacInitDataCallback);
    }

// function of link device page starts

    /*
     * function: 绑定已连接设备列表，获取已连接设备列表
     * input   : null
     * return  : null
     */
    function bindLinkDevice() {
        var data = {'method' : 'get', 'hosts_info' : {'table' : 'host_info'}};
        callAjax(data, bindLinkDeviceCallback);
    }

    /*
     * function: 获取已连解设备列表的回调函数
     * input   : result - ajax调用返回值
     * return  : null
     */
    function bindLinkDeviceCallback(result) {
        if (result.error_code !== 0) {
            dialog({'content' : l('error' + result.error_code), 'close' : true});
            return;
        }
        // 获取当前路由器中所有interface的MAC地址,来判断当前管理设备
        var data = {'method' : 'get', 'network' : {'name' : 'iface_mac'}};
        var ifaceMac;
        var user = {};
        user.link_devices_user = [];

        callAjax(data, function(res){
            if (res.error_code !== 0) {
                dialog({'content' : l('error' + res.error_code), 'close' : true});
                return;
            }
            ifaceMac = res.network.iface_mac.host;

            var linkDevs = result.hosts_info.host_info;
            var devNums = linkDevs.length;
            var hostName, ip, mac, isHost, devIndex, blocked, type;
            var isBind;
            var i = 0;
            $('#ipmac_link_dev_list').empty();
            for (i; i<devNums; i++) {
                for (var key in linkDevs[i]) {
                    hostName = linkDevs[i][key]['hostname'];
                    mac = linkDevs[i][key]['mac'];
                    ip = linkDevs[i][key]['ip'];
                    blocked = linkDevs[i][key]['blocked'];
                    type = linkDevs[i][key]['type'];
                    isHost = mac === ifaceMac ? true : false;
                    hostName = decodeURIComponent(hostName);
                    hostName = (hostName === '' ? l('anonymity_hostname') : hostName);

                    if (blocked === epTypes.unBlock && (type === epTypes.inet || type === epTypes.wirelessH)){
                    if($.inArray(ip, gBindDevIpArray) != -1) {
                        isBind = true;
                        user.link_devices_user.push({'devId' : key, 'name' : hostName, 'ip' : ip, 'mac' : mac, 'is_bind' : isBind, 'is_host' : isHost});
                    } else {
                        isBind = false;
                        user.link_devices_user.unshift({'devId' : key, 'name' : hostName, 'ip' : ip, 'mac' : mac, 'is_bind' : isBind, 'is_host' : isHost});
                    }
                }
            }
            }
            $('#ipmac_link_dev_list').render('ipmac_link_dev_list_template', user).trigger('create');
            $('input[name="link_dev_list"]').click(function() {
                clickLinkDevice($(this).attr('id'));
            });
            $.mobile.changePage('#link_dev_page');
        });
    }

    /*
     * function: 绑定选中设备的IP和MAC
     * input   : null
     * return  : null
     */
    function clickLinkDevice(id) {
        var id, spanText;
        var hostname, mac, ip;
        var data, userIndex;
        var isChoosed = false;

        hostname = $('#' + id + '_name').text();
        spanText = $('#' + id + '_ipmac').text();
        ip = spanText.substring(0, spanText.indexOf('/'));
        mac = spanText.substring(spanText.indexOf('/') + 1);

        if (getIndex(gSavedIpMacItemsArray, {'ip' : ip, 'mac' : mac}) != -1) {
            return;
        }

        userIndex = getUsableBindDevIndex();
        hostname = encodeURIComponent(hostname);
        data = {
            'method' : 'add',
            'ip_mac_bind' :
                            {
                                'table': 'user_bind',
                                'name' : userIndex,
                                'para' : {'ip' : ip, 'mac' : mac, 'hostname' : hostname}
                            }
        };

        loading(l('bindTip'), false);
        callAjax(data, function(result) {
            dismissLoading();
            $('#loading').remove();
            if(result.error_code === 0) {
                gBindDevIpArray.push(ip);
                gSavedIpMacItemsArray.push({'ip':ip, 'mac':mac});
                returnToMainPage();
            } else {
                gBindDevIndexArray.splice($.inArray(userIndex, gBindDevIndexArray), 1);
                dialog({'content' : l('error' + result.error_code), 'close' : true});
            }
        });
    }

    function getUsableBindDevIndex() {
        var i = 1;
        var index;
        for(i;;i++) {
            index = 'user_bind_' + i;
            if ($.inArray(index, gBindDevIndexArray) == -1) {
                gBindDevIndexArray.push(index);
                return index;
            }
        }
    }

    /*
     * function: 返回主页面并重新获取IP与MAC绑定信息
     * input   : null
     * return  : null
     */
    function clickLinkDevBack() {
          returnToMainPage();
    }

// function of link device page end

// function of add rule page start

    /*
     * function: 进入手动添加绑定规则页面
     * input   : null
     * return  : null
     */
    function addBindRule() {
        $('#add_ip_addr').val('');
        $('#add_mac_addr').val('');
        $('#add_dev_name').val('');
        $.mobile.changePage('#add_rule_page');
    }

    /*
     * function: 保存用户设置的绑定信息
     * input   : null
     * return  : null
     */
    function clickAddRuleSave() {
        var ip = $('#add_ip_addr').val();
        var mac = $('#add_mac_addr').val();
        var hostName = $('#add_dev_name').val();
        var index;
        var data;

        if (is_mac(mac) === true) {
            var errorCode = is_valid_ip(ip);
            if (errorCode === true) {
                /* 处理 webcore 没有检查网络号全0的情况 */
                var netID = ip.match(/^\d*/)[0];
                if (Number(netID) === 0) {
                    dialog({'content' : l('ip_net_err'), 'close' : true});
                    return;
                }

                if (getIndex(gSavedIpMacItemsArray, {'ip' : ip, 'mac' : mac}) != -1) {
                    dialog({'content' : l('error-40206'), 'close' : true});
                    return;
                }
                if (gPreAdded.ip === ip || gPreAdded.mac === mac) {
                    return;
                }

                hostName = encodeURIComponent(hostName);
                index = getUsableBindDevIndex();
                data = {
                            'method' : 'add',
                            'ip_mac_bind' :
                            {
                                'table': 'user_bind',
                                'name' : index,
                                'para' : {'ip' : ip, 'mac' : mac, 'hostname' : hostName}
                            }
                        };

                loading(l('bindTip'), false);
                callAjax(data, function(result) {
                    dismissLoading();
                    if (result.error_code === 0) {
                        gPreAdded = {'ip' : ip, 'mac' : mac};
                        gBindDevIpArray.push(ip);
                        gSavedIpMacItemsArray.push({'ip' : ip, 'mac' : mac});
                        returnToMainPage();
                    } else {
                        gBindDevIndexArray.splice($.inArray(index, gBindDevIndexArray), 1);
                        dialog({'content' : l('error' + result.error_code), 'close' : true});
                    }
                });
            } else {
                dialog({'content' : l('error' + errorCode), 'close': true});
            }
        } else {
            dialog({'content' : l('error' + is_mac(mac)), 'close' : true});
        }
    }

    /*
     * function: 获取初始化数据，返回到ip和mac绑定主页面
     * input   : null
     * return  : null
     */
    function clickAddRuleBack() {
        returnToMainPage()
    }
//function of add rule page end

//function of modify bind dev item start

    /*
     * function: 点击绑定列表条目，编辑条目信息
     * input   : null
     * return  : null
     */
    function modifyBindDevInfo(key) {
        var id = '#' + key;
        var hostName = $(id + '_hostname').text();
        var ipmac = $(id + '_ipmac').text();
        var ip = ipmac.substring(0, ipmac.indexOf('/'));
        var mac = ipmac.substring(ipmac.indexOf('/') + 1);

        var idx = getIndex(gSavedIpMacItemsArray, {'ip':ip, 'mac':mac});
        gSavedIpMacItemsArray[idx].isSelf = true;
        gPreMod = {'ip' : ip, 'mac' : mac, 'hostname': hostName};

        jumpToModifyBindDevPage(hostName, mac, ip, key);
    }

    function jumpToModifyBindDevPage(hostName, mac, ip, key) {
        $('#modify_dev_name').val(hostName);
        $('#modify_mac_addr').val(mac);
        $('#modify_ip_addr').val(ip);
        gModifyId = key;
        $.mobile.changePage('#modify_bind_dev_page');
    }

    function clickModifyBindDevSaveCallback(result) {
        dismissLoading();
        if(result.error_code === 0) {
            returnToMainPage();
        } else {
           dialog({'content' : l('error' + result.error_code), 'close' : true});
        }
    }

    function clickModifyBindDevSave() {
        var hostname, mac, ip;
        var userIndex, data;
        hostname = $('#modify_dev_name').val();
        mac = $('#modify_mac_addr').val();
        ip = $('#modify_ip_addr').val();
        if (is_mac(mac) === true) {
            if (is_valid_ip(ip) === true) {
                if (getIndex(gSavedIpMacItemsArray, {'ip' : ip, 'mac' : mac}) != -1) {
                    dialog({'content' : l('error-40206'), 'close' : true});
                    return;
                }
                if (gPreMod.ip === ip && gPreMod.mac === mac && gPreMod.hostname === hostname) {
                    return;
                }
                gPreMod = {'ip' : ip, 'mac' : mac, 'hostname': hostname};

                hostname = encodeURIComponent(hostname);
                data = {'method' : 'set',
                           'ip_mac_bind' : {},
                       };
                data.ip_mac_bind[gModifyId] = {'ip' : ip, 'mac' : mac, 'hostname' : hostname};
                loading(l('bindTip'), false);
                callAjax(data, function(res){
                    if (res.error_code === 0)
                    {
                        for (var i = 0,len = gSavedIpMacItemsArray.length; i < len; i++ ) {
                            if (gSavedIpMacItemsArray[i].isSelf) {
                                gSavedIpMacItemsArray[i] = {'ip': ip, 'mac': mac};
                            }
                        }
                    }
                    clickModifyBindDevSaveCallback(res);
				});
            } else {
                dialog({'content' : l('error' + is_valid_ip(ip)), 'close' : true});
            }
        } else {
            dialog({'content' : l('error' + is_mac(mac)), 'close' : true});
        }
    }

    function clickModifyBindDevBack() {
         returnToMainPage();
    }

//function of modify bind dev item end

//function of delete bind dev item start
    function confirmDeleteDev(key, ip) {
        dialog({'content': l('error_delete_title'), 'buttongroup' : {'left': l('cancel'), 'right' : l('confirm')}}, function(answer) {
            if (answer) {
                deleteBindDev(key, ip);
            }
        });
    }

    function deleteBindDev(key, ip) {
        var data;
        data = {
                    'method' : 'delete',
                    'ip_mac_bind' :
                    {
                        'name' :[key]
                    }
               };

        loading(l('unbindTip'), false);
        gBindDevIndexArray.splice($.inArray(key, gBindDevIndexArray), 1);
        callAjax(data, function(result) {
            dismissLoading();
            if(result.error_code === 0) {
                var idx = getIndex(gSavedIpMacItemsArray, {'ip' : ip});
                if (idx != -1)
                {
                    gSavedIpMacItemsArray.splice(idx, 1);
                }

                gBindDevIpArray.splice($.inArray(ip, gBindDevIpArray), 1);
                $('#' + key).parent().remove();
                if($('#ipmac_bind_list').find('*').length === 0) {
                    $('#ipmac_bind_list').addClass('hidden');
                    $('#blank_div').addClass('hidden');
                }
            } else {
                gBindDevIndexArray.push(key);
                dialog({'content' : l('error' + result.error_code), 'close' : true});
            }
        });
    }
//function of delete bind dev item end

    $(function(){
        $('#bind_link_dev_btn').click(function() {
            bindLinkDevice();
        });

        $('#link_dev_back').click(function() {
            clickLinkDevBack();
        });

        $('#add_bind_rule_btn').click(function() {
            addBindRule();
        });

        $('#add_rule_save').click(function() {
            clickAddRuleSave();
        });

        $('#add_rule_back').click(function() {
            clickAddRuleBack();
        });

        $('#modify_bind_dev_save').click(function() {
            clickModifyBindDevSave();
        });

        $('#modify_bind_dev_back').click(function() {
            clickModifyBindDevBack();
        });

    });
})(jQuery);
