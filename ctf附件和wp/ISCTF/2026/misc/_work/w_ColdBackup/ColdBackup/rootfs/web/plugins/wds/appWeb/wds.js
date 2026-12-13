(function($) {
    'use strict';

    var DHCP_AUTO  = 0;
    var DHCP_OPEN  = 1;
    var DHCP_CLOSE = 2;

    /* 标识当前桥接的频段
     * '2g' 代表2G
     * '5g' 代表双频机型的5G
     * '5g1'代表三频机型的5G band1
     * '5g4'代表三频机型的5G band4
     */
    var gCurWlan = '2g';

    /* WDS是否已配置 */
    var gWdsCfg = false;

    /* DHCP是否已开启 */
    var gDhcpState = DHCP_AUTO;

    /* 查询WDS状态次数 */
    var gWdsStatusCount = 0;

    /* 查询DHCPC状态次数 */
    var gWdsDhcpcCount = 0;

    /* 查询DHCPS状态次数 */
    var gWdsDhcpsCount = 0;

    /* 查询WDS扫描次数 */
    var gWdsScanCount = 0;

    /* 是否需要重新获取DHCP */
    var gNeedDhcp = false;

    /* 无线参数是否更改 */
    var gWiFiChanged = false;

    /*
     * LAN口模式
     * dynamic 自动
     * manual 手动
     */
    var gLanMode = 'dynamic';

    /*
     * 页面模式
     * 0 代表手动添加
     * 1 代表扫描添加
     */
    var gPageMode = 0;

    /*
     * 主路由器参数
     */
    var gRootApInfo = {
        '2g' :{'ssid': '', 'key': '', 'enable': ''},
        '5g' :{'ssid': '', 'key': '', 'enable': ''},
        '5g1':{'ssid': '', 'key': '', 'enable': ''},
        '5g4':{'ssid': '', 'key': '', 'enable': ''}
    };
    /*
     * 本路由器参数
     */
    var gHostApInfo = {
        '2g' :{'ssid': '', 'key': '', 'enable': ''},
        '5g' :{'ssid': '', 'key': '', 'enable': ''},
        '5g1':{'ssid': '', 'key': '', 'enable': ''},
        '5g4':{'ssid': '', 'key': '', 'enable': ''},
        'bs' :{'ssid': '', 'key': '', 'wifi_enable': '', 'bs_enable': ''}
    };

    /* 是否支持BS功能 */
    var gSupportBS = false;

    /* 是否支持WPA3 */
    var gSupportWpa3 = false;

    var BAND_1 = 0; /* 单频产品 */
    var BAND_2 = 1; /* 双频产品 */
    var BAND_3 = 2; /* 三频产品 */

    /* 路由器支持的频段数 */
    var gBandNum = BAND_2;

    /* 当前机型所能识别的前端加密类型 */
    var ENCRYPTION_NONE = '0';				// 无加密
    var ENCRYPTION_WPA2PSK_WPAPSK = '1';	// WPA2-PSK/WPA-PSK
    var ENCRYPTION_WEP = '2';				// WEP
    var ENCRYPTION_WPA2_WPA = '3';			// WPA2/WPA
    var ENCRYPTION_UNKNOWN = '4';			// 未知加密方式
    var ENCRYPTION_WPA2PSK_WPA3SAE = '5';	// WPA2-PSK/WPA3-SAE
    var ENCRYPTION_WPA3SAE = '6';			// WPA3-SAE
    var ENCRYPTION_WPA3 = '7';				// WPA3企业级

    /* 定义单/双/三频机型的配置名称 */
    var gKeyNames = [];
    gKeyNames[BAND_1] = {};
    gKeyNames[BAND_2] = {};
    gKeyNames[BAND_3] = {};
    gKeyNames[BAND_1].wlan_host      = {'2g':'wlan_host_2g'};
    gKeyNames[BAND_2].wlan_host      = {'2g':'wlan_host_2g', '5g':'wlan_host_5g'};
    gKeyNames[BAND_3].wlan_host      = {'2g':'wlan_host_2g', '5g1':'wlan_host_5g_1', '5g4': 'wlan_host_5g_4'};
    gKeyNames[BAND_1].wlan_wds       = {'2g':'wlan_wds_2g'};
    gKeyNames[BAND_2].wlan_wds       = {'2g':'wlan_wds_2g', '5g':'wlan_wds_5g'};
    gKeyNames[BAND_3].wlan_wds       = {'2g':'wlan_wds_2g', '5g1':'wlan_wds_5g_1', '5g4':'wlan_wds_5g_4'};;
    gKeyNames[BAND_1].wds_cfg_status = {'2g':'wds_cfg_status_2g'};
    gKeyNames[BAND_2].wds_cfg_status = {'2g':'wds_cfg_status_2g', '5g':'wds_cfg_status_5g'};
    gKeyNames[BAND_3].wds_cfg_status = {'2g':'wds_cfg_status_2g', '5g1':'wds_cfg_status_5g_1', '5g4':'wds_cfg_status_5g_4'};

    /* 定义各频段动作接口 */
    var gWDSModel = {
        '2g': {
            'start_dhcps_detect': {'method':'do','wireless':{'start_dhcps_detect_2g':null}},
            'wds_start':          function(para){return {'method':'do','wireless':{'wds_start_2g': para}};},
            'wlan_wds_dhcps':     {'method':'get','wireless':{'name':'wlan_wds_2g_dhcps'}},
            'wlan_wds_dhcpc':     {'method':'get','wireless':{'name':'wlan_wds_2g_dhcpc'}},
            'wlan_wds_status':    {'method':'get','wireless':{'name':'wlan_wds_2g_status'}},
            'set_wds':            function(para){return {'method':'set','wireless':{'wlan_wds_2g':para}};},
            'scan_start':         {'method':'do','wireless':{'scan_start_2g':null}},
            'wlan_scan_status':   'wlan_scan_2g_status',
            'wlan_scan':          'wlan_scan_2g'
        },
        '5g': {
            'start_dhcps_detect': {'method':'do','wireless':{'start_dhcps_detect_2g':null}},
            'wds_start':          function(para){return {'method':'do','wireless':{'wds_start_5g':para}};},
            'wlan_wds_dhcps':     {'method':'get','wireless':{'name':'wlan_wds_5g_dhcps'}},
            'wlan_wds_dhcpc':     {'method':'get','wireless':{'name':'wlan_wds_5g_dhcpc'}},
            'wlan_wds_status':    {'method':'get','wireless':{'name':'wlan_wds_5g_status'}},
            'set_wds':            function(para){return {'method':'set','wireless':{'wlan_wds_5g':para}};},
            'scan_start':         {'method':'do','wireless':{'scan_start_5g':null}},
            'wlan_scan_status':   'wlan_scan_5g_status',
            'wlan_scan':          'wlan_scan_5g'
        },
        '5g1': {
            'start_dhcps_detect': {'method':'do','wireless':{'start_dhcps_detect_2g':null}},
            'wds_start':          function(para){return {'method':'do','wireless':{'wds_start_5g_1':para}};},
            'wlan_wds_dhcps':     {'method':'get','wireless':{'name':'wlan_wds_2g_dhcps'}},
            'wlan_wds_dhcpc':     {'method':'get','wireless':{'name':'wlan_wds_2g_dhcpc'}},
            'wlan_wds_status':    {'method':'get','wireless':{'name':'wlan_wds_5g_1_status'}},
            'set_wds':            function(para){return {'method':'set','wireless':{'wlan_wds_5g_1':para}};},
            'scan_start':         {'method':'do','wireless':{'scan_start_5g_1':null}},
            'wlan_scan_status':   'wlan_scan_5g_1_status',
            'wlan_scan':          'wlan_scan_5g_1'
        },
        '5g4': {
            'start_dhcps_detect': {'method':'do','wireless':{'start_dhcps_detect_2g':null}},
            'wds_start':          function(para){return {'method':'do','wireless':{'wds_start_5g_4':para}};},
            'wlan_wds_dhcps':     {'method':'get','wireless':{'name':'wlan_wds_2g_dhcps'}},
            'wlan_wds_dhcpc':     {'method':'get','wireless':{'name':'wlan_wds_2g_dhcpc'}},
            'wlan_wds_status':    {'method':'get','wireless':{'name':'wlan_wds_5g_4_status'}},
            'set_wds':            function(para){return {'method':'set','wireless':{'wlan_wds_5g_4':para}};},
            'scan_start':         {'method':'do','wireless':{'scan_start_5g_4':null}},
            'wlan_scan_status':   'wlan_scan_5g_4_status',
            'wlan_scan':          'wlan_scan_5g_4'
        }
    };

    /* 待扫描到频段列表 */
    var scanList = {
        '2g' : false,
        '5g' : false,
        '5g1': false,
        '5g4': false
    };

    var gMainBssid = '';
    var gHostIp    = '';

    /* 定时函数标志 */
    var wdsStatusHandle;
    var wdsScanHandle;
    var wdsDhcpcHandle;
    var wdsDhcpsHandle;
    var reconnectHandle;

    /* 主界面返回按钮是否退出插件 */
    var mainBackQuit = true;

    /* 等待无线重启时间(单位s) */
    var gWdsRestartMaxTime = 0;

    /* 显示重连失败界面 */
    var gShowConnectFailTip = true;

    /* 是否通过TP-LINK ID登录 */
    var gCloudLogin = false;

    ready(checkLoginByCloud);

    $(function() {
        $('#wds_switch').slider({'disabled': true});
        $('#save').attr('disabled', 'disabled');

        /* 主界面返回按钮 */
        $('#main_back').click(function() {
            if (mainBackQuit === true) {
                plugin_quit();
            }
            else {
                mainBackQuit = true;
                showWdsInfo();
            }
        });

        /* WDS开关 */
        $('#wds_switch').change(function() {
            var val = $(this).val();

            if (val === 'on') {
                if (gLanMode !== 'dynamic') {
                    dialog({
                            content:l('lan_mode_chg_tip'),
                            close:false,
                            buttongroup:{
                                left:l('cancel'),
                                right:l('ok')
                            }
                        }, function(answer) {
                            if (answer) {
                                var data = {'method':'set','network':{'lan':{'ip_mode':'dynamic'}}};
                                callAjax(data, function(result) {
                                        if (result.error_code !== 0) {
                                            dialog({'content':l('error' + result.error_code), 'close':true}, null);
                                            return;
                                        }
                                        else {
                                            gLanMode = 'dynamic';
                                        }
                                });
                            }
                            else {
                                $('#wds_switch').val('off').slider('refresh').trigger('change');
                            }
                        });
                }

                $('.wds-switch-area').removeClass('hidden');
                if ($('.wds-info').hasClass('hidden') === false) {
                    $('#wds_switch_div').removeClass('add-border-bottom-line');
                }
            }
            else if (val === 'off') {
                $('.wds-switch-area').addClass('hidden');
                $('#wds_switch_tip').text('');
                $('#wds_switch_div').addClass('add-border-bottom-line');
            }
        });

        /* 保存按钮 */
        $('#save').click(saveWds);

        /* 各页面返回按钮 */
        $('#wds_page_add_cancel').click(function() {
            $('#wds_switch_tip').addClass('hidden');
            $.mobile.changePage('#wds_page_main');
        });

        $('#wds_page_scan_cancel').click(function() {
            $('#wds_switch_tip').addClass('hidden');
            $.mobile.changePage('#wds_page_main');
        });

        $('#wds_page_ip_back').click(function() {
            if (gPageMode === 0) {
                $.mobile.changePage('#wds_page_add');
            }
            else {
                $.mobile.changePage('#wds_page_scan');
            }
        });

        $('#wds_page_param_back').click(function() {
            $.mobile.changePage('#wds_page_ip');
        });

        $('#wds_page_reconnect_quit').click(function() {
            plugin_quit();
        });

        /* 手动添加后尝试连接 */
        $('#wds_add_next_btn').click(function() {
            addWdsBtnClick();
        });

        /* IP页面点击下一步 */
        $('#wds_page_ip_next').click(ipPageNextBtnClick);

        /* 无线参数设置页面点击下一步 */
        $('#wds_page_param_next').click(paramPageNextBtnClick);

        /* 更改桥接 */
        $('#wds_change_btn').click(function() {
            if ($(this).attr('disabled') === 'disabled') {
                return;
            }

            $('#wds_switch').val('on').slider('refresh').trigger('change');
            showWdsAdd();
            mainBackQuit = false;
            $.mobile.changePage('#wds_page_main');
        });

        /* 扫描添加 */
        $('#wds_add_scan').click(function() {
            gPageMode = 1;
            loading(l('loading_scan'), true, clearAllInterval);
            doScanStart();
        });

        /* 手动添加 */
        $('#wds_add_manual').click(function() {
            gPageMode = 0;
            $('#wds_ssid_input').val('');
            $('#wds_key_input').val('');
            $.mobile.changePage('#wds_page_add');
        });

        /* 扫描列表项点击事件 */
        $('#wds_scan_list').on('click', 'li', function() {
            wdsScanListItemClick($(this));
        });

        /* 扫描列表刷新 */
        $('#scan_refresh').click(function() {
            $('#wds_scan_list').empty();
            loading(l('loading_scan'), true, clearAllInterval);
            doScanStart();
        });
    });

    /* 手动添加页面点击下一步触发 */
    function addWdsBtnClick() {
        var ssid = $('#wds_ssid_input').val();
        var key = $('#wds_key_input').val();

        //检查SSID是否为空
        if (ssid === '') {
            dialog({
                content:l('ssid_empty_tip'),
                close:true,
            }, null);
            return;
        }

        //检查密码合法性
        if ((!wdsKeyLengthValid(key)) || (!(wdsKeyValid(key)))) {
            dialog({
                content:l('key_invalid_tip'),
                close:true,
            }, null);
            return;
        }

        gRootApInfo['2g' ].ssid = ssid;
        gRootApInfo['5g' ].ssid = ssid;
        gRootApInfo['5g1'].ssid = ssid;
        gRootApInfo['5g4'].ssid = ssid;
        gRootApInfo['2g' ].key  = key;
        gRootApInfo['5g' ].key  = key;
        gRootApInfo['5g1'].key  = key;
        gRootApInfo['5g4'].key  = key;

        for (var freq in scanList) {
            if (scanList[freq]) {
                gCurWlan = freq;
                break;
            }
        }

        gWdsCfg = false;
        gNeedDhcp = true;
        gMainBssid = '';

        loading(l('loading'), true, clearAllInterval);
        setWds();
    }

    /* IP设置页面点击下一步触发 */
    function ipPageNextBtnClick() {
        //检查IP合法性
        var ip = $('#wds_page_ip_input').val();
        if (is_valid_ip(ip) !== true) {
            dialog({
                content:l('error' + is_valid_ip(ip)),
                close:true,
            }, null);
            return;
        }

        gHostIp = ip;

        $('#wds_page_param_ssid_input').val(gRootApInfo[gCurWlan].ssid);
        $('#wds_page_param_key_input').val(gRootApInfo[gCurWlan].key);
        $.mobile.changePage('#wds_page_param');
    }

    function paramPageNextBtnClick() {
        var ssid = $('#wds_page_param_ssid_input').val();
        var key  = $('#wds_page_param_key_input').val();
        var fakeCurWlan = gCurWlan;

        if (gSupportBS && '1' === gHostApInfo['bs'].bs_enable) {
            fakeCurWlan = 'bs';
        }

        //检查SSID是否为空
        if (ssid === '') {
            dialog({
                content:l('ssid_empty_tip'),
                close:true,
            }, null);
            return;
        }


        //检查密码是否合法
        if ((!wdsKeyLengthValid(key)) || (!(wdsKeyValid(key)))) {
            dialog({
                content:l('key_invalid_tip'),
                close:true,
            }, null);
            return;
        }

        if (gHostApInfo[fakeCurWlan].ssid !== ssid ||
            gHostApInfo[fakeCurWlan].key !== key) {
            gWiFiChanged = true;
        }

        gHostApInfo[fakeCurWlan].ssid = ssid;
        gHostApInfo[fakeCurWlan].key  = key;
        setWlanParam(fakeCurWlan);
    }

    function getModuleSpecCallback(result) {
        if (result.error_code !== 0) {
            dialog({'content':l('error' + result.error_code), 'close':true}, null);
            return;
        }

        var nms = result['function'].new_module_spec;
        gSupportBS = (1 === parseInt(nms.wlan_bs));

        /* 产品支持的频段数 */
        if (nms.wireless5g_1_channel) {
            gBandNum = BAND_3;
        } else if (nms.wireless5g_channel) {
            gBandNum = BAND_2;
        } else {
            gBandNum = BAND_1;
        }

        // 当前先认为WPA3属性为全频段共有属性，若2.4G有，则可认为全频段都有
        if (nms.wlan_service_attr_2g && $.inArray('auth', nms.wlan_service_attr_2g) != -1) {
            if (nms.support_wlan_auth_type_2g) {
                for (var i = 0; i < nms.support_wlan_auth_type_2g.length; i++) {
                    if (parseInt(nms.support_wlan_auth_type_2g[i]) == 3 ||
                        parseInt(nms.support_wlan_auth_type_2g[i]) == 4) {
                            gSupportWpa3 = true;
                                break;
                    }
                }
            }
        }

        getWdsInfo();
    }

    function getWdsInfo() {
        var data = {'method':'get', 'wireless':{'name': []},'network':{'name':'lan'},'dhcpd':{'name':["udhcpd"]}};
        for (var name in gKeyNames[gBandNum]) {
            $.each(gKeyNames[gBandNum][name], function(key, val) {
                data.wireless.name.push(val);
            });
        }

        // 是否支持Band Steering
        if (gSupportBS) {
            data.wireless.name.push('wlan_bs');
        }

        callAjax(data, function(result) {
            if (result.error_code !== 0) {
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }

            $.each(gKeyNames[gBandNum].wlan_host, function(key, val) {
                gHostApInfo[key].enable = decodeURIComponent(result.wireless[val].enable);
                gHostApInfo[key].ssid = decodeURIComponent(result.wireless[val].ssid);
                gHostApInfo[key].key = (result.wireless[val].encryption === '0') ? '' : decodeURIComponent(result.wireless[val].key);
            });

            $.each(gKeyNames[gBandNum].wlan_wds, function(key, val) {
                gRootApInfo[key].enable = decodeURIComponent(result.wireless[val].enable);
                gRootApInfo[key].ssid = decodeURIComponent(result.wireless[val].ssid || '');
                gRootApInfo[key].key = (result.wireless[val].encryption === '0') ? '' : decodeURIComponent(result.wireless[val].key || '');
            });

            if (result.wireless.wlan_bs) {
                gHostApInfo['bs'].wifi_enable = decodeURIComponent(result.wireless.wlan_bs.wifi_enable);
                gHostApInfo['bs'].bs_enable = decodeURIComponent(result.wireless.wlan_bs.bs_enable);
                gHostApInfo['bs'].ssid = decodeURIComponent(result.wireless.wlan_bs.ssid);
                gHostApInfo['bs'].key = (result.wireless.wlan_bs.encryption === '0') ? '' : decodeURIComponent(result.wireless.wlan_bs.key);
            }

            // 初始化无线扫描列表
            if (gSupportBS && '1' === gHostApInfo['bs'].bs_enable) {
                for (var freq in gKeyNames[gBandNum].wlan_wds) {
                    scanList[freq] = true;
                }
            } else {
                for (var freq in gHostApInfo) {
                    if ('bs' !== freq) {
                        scanList[freq] = ('1' === gHostApInfo[freq].enable);
                    }
                }
            }

            //LAN参数
            gLanMode = result.network.lan.ip_mode;
            gHostIp = result.network.lan.ipaddr;

            //DHCP参数
            if (result.dhcpd.udhcpd.auto === '1') {
                gDhcpState = DHCP_AUTO;
            } else if (result.dhcpd.udhcpd.enable === '1') {
                gDhcpState = DHCP_OPEN;
            } else {
                gDhcpState = DHCP_CLOSE;
            }

            var wdsStatus = 'idle';
            for (var freq in gRootApInfo) {
                var ssidLen = gRootApInfo[freq].ssid.length;
                var keyname = gKeyNames[gBandNum].wds_cfg_status[freq];

                if (ssidLen > 0) {
                    gCurWlan = freq;
                    gWdsCfg = true;
                    wdsStatus = result.wireless[keyname].status;
                }
            }

            if (!gWdsCfg) { // WDS未配置
                gNeedDhcp = true;
                showWdsAdd();
            } else if ('unfinished' === wdsStatus) { // WDS配置一半
                showWdsAdd();
                dialog({
                    content:l('cfg_not_complete_tip_1') + gRootApInfo[gCurWlan].ssid + l('cfg_not_complete_tip_2'),
                    close:false,
                    buttongroup:{
                        left:l('cancel'),
                        right:l('continue')
                    }
                }, function(answer) {
                    if (answer) {
                        gWdsCfg = false;
                        gNeedDhcp = true;
                        loading(l('loading'), true, clearAllInterval);
                        clearInterval(wdsStatusHandle);
                        wdsStatusHandle = setInterval(getWdsStatus, 2000);
                    }
                });
            } else { // WDS已配置完
                fillWdsInfo();
                showWdsInfo();

                if ('1' === gRootApInfo[gCurWlan].enable) {
                    gNeedDhcp = false;
                    $('#wds_switch_tip').text(l('connecting'));
                    clearInterval(wdsStatusHandle);
                    wdsStatusHandle = setInterval(getWdsStatus, 2000);
                }
            }

            // 恢复按钮可用状态
            if (!gCloudLogin) {
                $('#wds_switch').slider({'disabled': false});
                $('#save').removeAttr('disabled');
            }
        });
    }

    function fillWdsInfo() {
        var fakeCurWlan = gCurWlan;

        if (gSupportBS && '1' === gHostApInfo['bs'].bs_enable) {
            fakeCurWlan = 'bs';
        }

        $('#wds_info_host_ssid_span').text(gHostApInfo[fakeCurWlan].ssid);

        if ('' === gHostApInfo[fakeCurWlan].key) {
            $('#wds_info_host_key_span').text(l('no_encryption'));
        } else {
            $('#wds_info_host_key_span').text(gHostApInfo[fakeCurWlan].key);
        }

        $('#wds_info_main_ssid_span').text(gRootApInfo[gCurWlan].ssid);

        if ('' === gRootApInfo[gCurWlan].key) {
            $('#wds_info_main_key_span').text(l('no_encryption'));
        } else {
            $('#wds_info_main_key_span').text(gRootApInfo[gCurWlan].key);
        }

        if ('1' === gRootApInfo[gCurWlan].enable) {
            $('#wds_switch').val('on').slider('refresh').trigger('change');
        } else {
            $('#wds_switch').val('off').slider('refresh').trigger('change');
        }

        $('#wds_info_host_ip_span').text(gHostIp);

        switch (gDhcpState) {
            case DHCP_AUTO:
                $('#wds_info_host_dhcp_span').text(l('dhcp_auto'));
                break;

            case DHCP_OPEN:
                $('#wds_info_host_dhcp_span').text(l('dhcp_open'));
                break;

            case DHCP_CLOSE:
                $('#wds_info_host_dhcp_span').text(l('dhcp_close'));
                break;
        }
    }

    /* 保存WDS配置 */
    function setWds() {
        var wdsC = {};
        var data = gWDSModel[gCurWlan].set_wds(wdsC);
        wdsC.enable = '1';
        wdsC.ssid = encodeURIComponent(gRootApInfo[gCurWlan].ssid);
        wdsC.bssid = gMainBssid;

        if ('' !== gRootApInfo[gCurWlan].key) {
            wdsC.encryption = '1';
            wdsC.key = encodeURIComponent(gRootApInfo[gCurWlan].key);
        } else {
            wdsC.encryption = '0';
        }

        callAjax(data, function(result) {
            if (result.error_code !== 0) {
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }

            gRootApInfo[gCurWlan].enable = '1';

            //无线最大重启时间
            if (result.wait_time) {
                gWdsRestartMaxTime = parseInt(result.wait_time, 10);
            }

            doWdsStart();
        }, {error:function(){
            setWds();
        }});
    }

    /* 发起WDS连接 */
    function doWdsStart() {
        //WIFI断开前,保存相关参数
        saveCurrentWifi();

        var data = gWDSModel[gCurWlan].wds_start({'set_ip_immediate':'0'});
        callAjax(data, function(result) {
            if (result.error_code !== 0) {
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }

            $('#wds_switch_tip').text(l('connecting'));

            //5s后尝试重连
            if (gWdsRestartMaxTime > 0) {
                setTimeout(function() {
                    gShowConnectFailTip = true;
                    startConnectWifi();
                    clearInterval(reconnectHandle);
                    reconnectHandle = setInterval(function() {
                        var data = {'method':'get_app', 'app':{'name':'wifi_status'}};
                        callAjax(data, function(result) {
                            var status = result.wifi_status.status;
                            switch (status) {
                                case '0':
                                    if (gShowConnectFailTip === true) {
                                        gShowConnectFailTip = false;
                                        dismissLoading();

                                        $('#wds_page_reconnect_ssid_2g').text(gHostApInfo['2g'].ssid);
                                        if ('' !== gHostApInfo['2g'].key) {
                                            $('#wds_page_reconnect_key_2g').text(gHostApInfo['2g'].key);
                                        } else {
                                            $('#wds_page_reconnect_key_2g').text(l('no_encryption'));
                                        }

                                        if (BAND_2 === gBandNum) {
                                            $('#reconnect_5g').removeClass('hidden');
                                            $('#wds_page_reconnect_ssid_5g').text(gHostApInfo['5g'].ssid);
                                            if ('' !== gHostApInfo['5g'].key) {
                                                $('#wds_page_reconnect_key_5g').text(gHostApInfo['5g'].key);
                                            } else {
                                                $('#wds_page_reconnect_key_5g').text(l('no_encryption'));
                                            }
                                        } else if (BAND_3 === gBandNum) {
                                            $('#reconnect_5g').removeClass('hidden');
                                            $('#reconnect_5g_4').removeClass('hidden');
                                            $('#wds_page_reconnect_ssid_5g').text(gHostApInfo['5g1'].ssid);
                                            $('#wds_page_reconnect_ssid_5g_4').text(gHostApInfo['5g4'].ssid);
                                            if ('' !== gHostApInfo['5g1'].key) {
                                                $('#wds_page_reconnect_key_5g').text(gHostApInfo['5g1'].key);
                                            } else {
                                                $('#wds_page_reconnect_key_5g').text(l('no_encryption'));
                                            }
                                            if ('' !== gHostApInfo['5g4'].key) {
                                                $('#wds_page_reconnect_key_5g_4').text(gHostApInfo['5g4'].key);
                                            } else {
                                                $('#wds_page_reconnect_key_5g_4').text(l('no_encryption'));
                                            }
                                        }

                                        $.mobile.changePage('#wds_page_reconnect');
                                    }
                                    break;

                                case '2':
                                    clearInterval(reconnectHandle);
                                    if (gShowConnectFailTip === false) {
                                        if (gPageMode === 0) {
                                            $.mobile.changePage('#wds_page_add');
                                        }
                                        else {
                                            $.mobile.changePage('#wds_page_scan');
                                        }
                                        loading(l('loading'), true, clearAllInterval);
                                    }
                                    clearInterval(wdsStatusHandle);
                                    wdsStatusHandle = setInterval(getWdsStatus, 2000);
                                    break;
                            }
                        });
                    }, 1000);
                }, 5000);
            }
            else {
                clearInterval(wdsStatusHandle);
                wdsStatusHandle = setInterval(getWdsStatus, 2000);
            }
        }, {error:function(){
            doWdsStart();
        }});
    }

    /* 获取WDS连接状态 */
    function getWdsStatus() {
        //超过尝试次数,连接失败
        if (gWdsStatusCount > 15) {
            clearInterval(wdsStatusHandle);
            gWdsStatusCount = 0;

            function tryNextBand(band) {
                var bands = ['2g', '5g', '5g1', '5g4'];
                var find = false, next;
                for (var i = 0; i < bands.length; i++) {
                    next = bands[i+1];
                    if (!find) {
                        if (band === bands[i]) {
                            find = true;
                            if (null !== next && "1" === gHostApInfo[next].enable) {
                                return next;
                            }
                        }
                    } else if (null !== next && "1" === gHostApInfo[next].enable) {
                        return next;
                    }
                }

                return null;
            }

            // 如果是手动添加，则需要尝试不同频段
            if (0 === gPageMode) {
                var next = tryNextBand(gCurWlan);
                if (null !== next) {
                    gCurWlan = next;
                    setWds();
                    return;
                }
            }

            dismissLoading();
            $('#wds_switch_tip').text(l('connect_fail'));

            if (gWdsCfg === false) {
                openRetryDialog('wds_status');
            }
            return;
        }

        var data = gWDSModel[gCurWlan].wlan_wds_status;
        callAjax(data, function(result) {
            if (result.error_code !== 0) {
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }

            var status = result.wireless[data.wireless.name].status;
            switch (status) {
                case '0': //未连接
                case '1': //正在连接
                    gWdsStatusCount++;
                    break;
                case '2': //已连接
                    clearInterval(wdsStatusHandle);
                    $('#wds_switch_tip').text(l('connected'));
                    gWdsStatusCount = 0;

                    if (gWdsCfg === false) {
                        if (gLanMode === 'dynamic') {
                            clearInterval(wdsDhcpsHandle);
                            wdsDhcpsHandle = setInterval(getWdsDhcps, 2000);
                        }
                        else {
                            // wds开启时，gLanMode一定为dynamic（需求如此）
                            //toManualIpPage();
                        }
                    }
                    else if (gNeedDhcp === true){
                        clearInterval(wdsDhcpcHandle);
                        wdsDhcpcHandle = setInterval(getWdsDhcpc, 2000);
                    }
                    break;
            }
        });
    }

    /* 发起无线扫描 */
    function doScanStart() {
        /* 依次扫描各频段 */
        for (var freq in scanList) {
            if (scanList[freq]) {
                callAjax(gWDSModel[freq].scan_start, null);
            }
        }

        clearInterval(wdsScanHandle);
        wdsScanHandle = setInterval(getWdsScanStatus, 2000);
    }

    /* 获取WDS扫描状态 */
    function getWdsScanStatus() {
        if (gWdsScanCount > 15) {
            clearInterval(wdsScanHandle);
            dismissLoading();
            gWdsScanCount = 0;
            openRetryDialog('wds_scan');
            return;
        }

        var data = {'method':'get', 'wireless':{'name':[]}};
        for (var freq in scanList) {
            if (scanList[freq]) {
                data.wireless.name.push(gWDSModel[freq].wlan_scan_status);
            }
        }

        callAjax(data, function(result) {
            if (result.error_code !== 0) {
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }

            var finish = true;
            for (var name in result.wireless) {
                if ('1' !==  result.wireless[name].status) {
                    finish = false;
                }
            }

            if (finish) {
                // 扫描完成
                clearInterval(wdsScanHandle);
                gWdsScanCount = 0;
                getWdsScanList();
            } else {
                // 继续扫描
                gWdsScanCount++;
            }
        });
    }

    /* 获取WDS扫描列表 */
    function getWdsScanList() {
        var data = {'method':'get', 'wireless':{'table':[]}};
        for (var freq in scanList) {
            if (scanList[freq]) {
                data.wireless.table.push(gWDSModel[freq].wlan_scan);
            }
        }

        callAjax(data, function(result) {
            if (result.error_code !== 0) {
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }

            var list = {'list':[]};
            for (var freq in scanList) {
                if (scanList[freq]) {
                    var name = gWDSModel[freq].wlan_scan;
                    list.list = list.list.concat(getItemList(result.wireless[name], freq));
                }
            }

            list.list.sort(function(pre, next) {
                if (pre.rssi > next.rssi) {
                    return -1;
                }
                else if (pre.rssi === next.rssi) {
                    return 0;
                }
                else {
                    return 1;
                }
            });

            dismissLoading();
            $('#wds_scan_list').render('wds_scan_list_template', list).trigger('create');
            $.mobile.changePage('#wds_page_scan');
        }, {error:function(){
            getWdsScanList();
        }});
    }

    function getItemList(list, wlan) {
        var result = [];
        for (var i = 0; i < list.length; i++) {
            for (var key in list[i]) {
                var obj = list[i][key];
                var ap = {};

                //防止编码错误导致列表无法显示
                try {
                    ap.ssid = decodeURIComponent(obj.ssid);
                }
                catch (e) {
                    ap.ssid = obj.ssid;
                }
                ap.encryption = obj.encryption;

                ap.bssid = obj.bssid;

                if (ap.encryption === '0') {
                    ap.hidden = 'hidden';
                }
                else {
                    ap.hidden = '';
                }

                var rssi = parseInt(obj.rssi, 10);
                ap.rssi = rssi;

                if ((rssi >= 0) && (rssi < 10)) {
                    ap.power = 'power_0.png';
                }
                else if ((rssi >= 10) && (rssi < 30)) {
                    ap.power = 'power_1.png';
                }
                else if ((rssi >= 30) && (rssi < 50)) {
                    ap.power = 'power_2.png';
                }
                else {
                    ap.power = 'power_3.png';
                }

		ap.freq_info = wlan == '2g' ? '2.4G' : wlan.toUpperCase();

                ap.wlan = wlan;
                result.push(ap);
            }
        }

        return result;
    }

    /* 获取DHCPS探测结果 */
    function getWdsDhcps() {
        if (gWdsDhcpsCount > 15) {
            clearInterval(wdsDhcpsHandle);
            dismissLoading();
            gWdsDhcpsCount = 0;

            if (gWdsCfg === false) {
                openRetryDialog('wds_status');
            }
            return;
        }

        var data = gWDSModel[gCurWlan].wlan_wds_dhcps;
        callAjax(data, function(result) {
            if (result.error_code !== 0) {
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }

            var dhcps = result.wireless[data.wireless.name];
            if (dhcps.status === '0') {
                gWdsDhcpsCount++;
            }
            else {
                clearInterval(wdsDhcpsHandle);
                gWdsDhcpsCount = 0;

                if (dhcps.result === '0') {
                    showDhcpcFail();
                }
                else {
                    clearInterval(wdsDhcpcHandle);
                    wdsDhcpcHandle = setInterval(getWdsDhcpc, 2000);
                }
            }
        });
    }

    /* 获取DHCPC探测结果 */
    function getWdsDhcpc() {
        if (gWdsDhcpcCount > 15) {
            clearInterval(wdsDhcpcHandle);
            dismissLoading();
            gWdsDhcpcCount = 0;

            if (gWdsCfg === false) {
                showDhcpcFail();
            }
            return;
        }

        var data = gWDSModel[gCurWlan].wlan_wds_dhcpc;
        callAjax(data, function(result) {
            if (result.error_code !== 0) {
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }

            var dhcpc = result.wireless[data.wireless.name];
            switch (dhcpc.status) {
                //正在获取
                case '0':
                    gWdsDhcpcCount++;
                    break;

                //获取失败
                case '1':
                    clearInterval(wdsDhcpcHandle);
                    dismissLoading();
                    gWdsDhcpcCount = 0;

                    if (gWdsCfg === false) {
                        showDhcpcFail();
                    }
                    break;

                //获取成功
                case '2':
                    clearInterval(wdsDhcpcHandle);
                    dismissLoading();
                    gWdsDhcpcCount = 0;

                    var ip = dhcpc.ip;
                    if (gWdsCfg === true) {
                        /* if (gHostIp !== ip) {
                            gHostIp = ip;
                            setLanIp();
                        }
                        */

                        // 即使获取到的IP地址和当前IP一致，也配置下去，保证WDS流程走完
                        gHostIp = ip;
                        setLanIp();
                    }
                    else {
                        toDynamicIpPage(ip);
                    }
                    break;
            }
        });
    }

    /* 设置无线参数 */
    function setWlanParam(freq) {
        var data = {
            'method':'set',
            'dhcpd':{'udhcpd':{'enable':'0', 'auto':'1'}},
            'network':{'lan':{'ip_mode':'dynamic', 'ipaddr':gHostIp}},
            'wireless': { }
        };

        var hostArg = {};
        hostArg.key  = encodeURIComponent(gHostApInfo[freq].key);
        hostArg.ssid = encodeURIComponent(gHostApInfo[freq].ssid);
        hostArg.encryption = ('' === hostArg.key ? '0' : '1');

        if ('bs' === freq) {
            data.wireless.wlan_bs = hostArg;
        } else {
            var name = gKeyNames[gBandNum].wlan_host[freq];
            data.wireless[name] = hostArg;
        }

        if (gWiFiChanged) {
            var encryptStr = ('' === hostArg.key ? l('no_encryption') : hostArg.key);
            dialog({'content':l('reconnect_tip') + l('reconnect_ssid') + hostArg.ssid + " " + l('reconnect_key')  + encryptStr, 'close':true}, null);
        } else {
            loading(l('loading'), true, null);
        }

        callAjax(data, function(result) {
            if (result.error_code !== 0) {
                dismissLoading();
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }

            gDhcpState = DHCP_AUTO;
            applyLanConfig();

            fillWdsInfo();
            showWdsInfo();
            dismissLoading();
            $.mobile.changePage('#wds_page_main');
        });
    }

    /* 设置LAN口IP及模式为自动 */
    function setLanIp() {
        var data = {
            'method':'set',
            'network':{
                'lan':{
                    'ip_mode':'dynamic',
                    'ipaddr':gHostIp,
                }
            }
        };

        callAjax(data, function(result) {
            if (result.error_code !== 0) {
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }

            //使IP生效
            applyLanConfig();

            if (gWdsCfg === false) {
                gWdsCfg = true;

                fillWdsInfo();
                showWdsInfo();
                $.mobile.changePage('#wds_page_main');
            }
        }, {error:function(){
            setLanIp;
        }});
    }

    function applyLanConfig() {
        var data = {'method':'do','network':{'apply_lan_config':null}};
        callAjax(data, function(result) {
            if (result.error_code !== 0) {
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }
        });
    }

    function showDhcpcFail()
    {
        clearInterval(wdsDhcpsHandle);
        clearInterval(wdsDhcpcHandle);
        gWdsDhcpsCount = 0;
        gWdsDhcpcCount = 0;
        dismissLoading();

        dialog({
            content:l('wds_dhcpc_fail'),
            close:false,
            buttongroup:{
                left:l('back'),
                right:l('retry')
            }
        }, function(answer) {
            if (answer) {
                loading(l('loading'), true, function() {
                    clearInterval(wdsDhcpsHandle);
                    clearInterval(wdsDhcpcHandle);
                    gWdsDhcpsCount = 0;
                    gWdsDhcpcCount = 0;
                });

                var data = gWDSModel[gCurWlan].start_dhcps_detect;
                callAjax(data, function(result) {
                    wdsDhcpsHandle = setInterval(getWdsDhcps, 2000);
                });
            }
        });
    }

    /* 跳转到手动设置IP页面 */
    /*
    function toManualIpPage() {
        dismissLoading();
        $('#wds_page_ip_legend').text(l('ip_manual_tip'));
        $('#wds_page_ip_input').val(gHostIp);
        $('#wds_page_ip_manual_area').removeClass('hidden');
        $.mobile.changePage('#wds_page_ip');
    }
    */

    /* 跳转到自动获取IP页面 */
    function toDynamicIpPage(ip) {
        dismissLoading();
        $('#wds_page_ip_legend').text(l('ip_dynamic_tip') + ip);
        $('#wds_page_ip_input').val(ip);
        $('#wds_page_ip_manual_area').addClass('hidden');
        $.mobile.changePage('#wds_page_ip');
    }

    function wdsScanListItemClick(obj) {
        var EXTRAINPUT = '<div id="dialog_key_valid_div" class="hidden">'                                           +
                             '<img id="red_sign" src="../webcore/images/red-sign.png"/>'                            +
                             '<span id="dialog_key_valid_span" role="message"></span>'                              +
                         '</div>'                                                                                   +
                         '<div id="dialog_key_div">'                                                                +
                             '<input type="text" id="dialog_key_input" maxlength="63" placeholder="' + l('dialog_key_rule') + '">' +
                         '</div>';

        var wlan = obj.children('b').eq(0).text();
        var encryption = obj.children('b').eq(1).text();
        var bssid = obj.children('b').eq(2).text();
        var ssid = obj.children('span').eq(0).text();

        switch (encryption) {
            //未加密
            case ENCRYPTION_NONE:
                dialog({
                    content:l('header_dialog_confirm_l') + ssid + l('header_dialog_confirm_r'),
                    close:false,
                    buttongroup:{
                        left:l('cancel'),
                        right:l('ok')
                    }
                }, function(answer) {
                    if (answer) {
                        gCurWlan = wlan;
                        gRootApInfo[gCurWlan].ssid = ssid;
                        gRootApInfo[gCurWlan].key  = '';

                        gMainBssid = bssid;
                        gWdsCfg = false;
                        gNeedDhcp = true;

                        loading(l('loading'), true, clearAllInterval);
                        setWds();
                    }
                });

                break;

            //加密，当前仅支持WPA2-PSK/WPA-PSK、WPA2-PSK/WPA3-SAE和WPA3-SAE
            case ENCRYPTION_WPA2PSK_WPAPSK:
            case ENCRYPTION_WPA2PSK_WPA3SAE:
            case ENCRYPTION_WPA3SAE:
                if (encryption == ENCRYPTION_WPA2PSK_WPAPSK || (gSupportWpa3))
                {
                    dialog({
                        content:l('header_dialog_key_l') + ssid + l('header_dialog_key_r'),
                        extrainput:EXTRAINPUT,
                        bluesign:true,
                        close:false,
                        buttongroup:{
                            left:l('cancel'),
                            right:l('ok')
                        }
                    }, function(answer) {
                        if (answer) {
                            var key = $('#dialog_key_input').val();

                            //检查密码是否为空
                            if (key === '') {
                                $('#dialog_key_valid_span').text(l('dialog_key_empty_tip'));
                                $('#dialog_key_valid_div').removeClass('hidden');
                                return false;
                            }

                            //检查密码合法性
                            if ((!wdsKeyLengthValid(key)) || (!(wdsKeyValid(key)))) {
                                $('#dialog_key_valid_span').text(l('dialog_key_invalid_tip'));
                                $('#dialog_key_valid_div').removeClass('hidden');
                                return false;
                            }

                            gCurWlan = wlan;
                            gRootApInfo[gCurWlan].ssid = ssid;
                            gRootApInfo[gCurWlan].key  = key;

                            gMainBssid = bssid;
                            gWdsCfg = false;
                            gNeedDhcp = true;

                            loading(l('loading'), true, clearAllInterval);
                            setWds();
                        }
                    });
                    break;
                } else {
                    dialog({
                        content:l('encryption_not_support_tip'),
                        close:true,
                        }, null);
                    break;
                }
            //未知加密方式
            default:
                dialog({
                    content:l('encryption_not_support_tip'),
                    close:true,
                }, null);
                break;
        }
    }

    function showWdsInfo() {
        $('#save').removeClass('hidden');
        $('.wds-info').removeClass('hidden');
        $('.wds-add').addClass('hidden');
        $('#wds_switch_tip').removeClass('hidden');

        if ($('#wds_switch').val() === 'on') {
            $('#wds_switch_div').removeClass('add-border-bottom-line');
        }
    }

    function showWdsAdd() {
        $('#save').addClass('hidden');
        $('.wds-add').removeClass('hidden');
        $('.wds-info').addClass('hidden');
        $('#wds_switch_tip').addClass('hidden');
        $('#wds_switch_div').addClass('add-border-bottom-line');
    }

    function wdsKeyLengthValid(val) {
        if ((val.length > 0) && (val.length < 8)) {
            return false;
        }
        return true;
    }

    function wdsKeyValid(val) {
        var reg = /^[\x20-\x7e]*$/g;
        return reg.test(val);
    }

    function saveWds() {
        if ($(this).attr('disabled') === 'disabled') {
            return;
        }

        var switchActive = $('#wds_switch').val() === 'on';
        var wdsEnable = gRootApInfo[gCurWlan].enable === '1';

        // 开关状态未改变
        if (switchActive === wdsEnable) {
            return;
        }

        var enable = switchActive ? '1' : '0';
        var data = gWDSModel[gCurWlan].set_wds({'enable': enable});

        loading(l('is_saving'), false);
        callAjax(data, function(result) {
            dismissLoading();
            if (result.error_code !== 0) {
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }

            gRootApInfo[gCurWlan].enable = enable;

            if (switchActive) {
                gNeedDhcp = true;
                loading(l('loading'), true, clearAllInterval);
                setWds();
            } else {
                doWdsStart();
                plugin_quit();
            }
        }, {error:function(){
            saveWds();
        }});
    }

    function openRetryDialog(type) {
        var tip = '';
        if (type === 'wds_status') {
            tip = l('loading_status_fail');
        }
        else {
            tip = l('loading_scan_fail');
        }

        dialog({
            content:tip,
            close:false,
            buttongroup:{
                left:l('back'),
                right:l('retry')
            }
        }, function(answer) {
            if (answer) {
                if (type === 'wds_status') {
                    loading(l('loading'), true, clearAllInterval);
                    $('#wds_switch_tip').text(l('connecting'));
                    clearInterval(wdsStatusHandle);
                    wdsStatusHandle = setInterval(getWdsStatus, 2000);
                }
                else {
                    loading(l('loading_scan'), true, clearAllInterval);
                    clearInterval(wdsScanHandle);
                    wdsScanHandle = setInterval(getWdsScanStatus, 2000);
                }
            }
        });
    }

    function clearAllInterval() {
        clearInterval(wdsStatusHandle);
        clearInterval(wdsScanHandle);
        clearInterval(wdsDhcpcHandle);
        clearInterval(wdsDhcpsHandle);
        clearInterval(reconnectHandle);
        stopConnectWifi();
    }

    function checkLoginByCloud() {
        var data = {'method':'get_app', 'app':{'name':'login_type'}};
        callAjax(data, function(result) {
            if (result.login_type.type === 'cloud') {
                $('#wds_change_btn').attr('disabled', 'disabled');

                dialog({
                    content:l('login_by_cloud_tip'),
                    close:true,
                }, null);
            }

            gCloudLogin = result.login_type.type === 'cloud';

            data = {'method':'get', 'function':{'name':'new_module_spec'}};
            callAjax(data, getModuleSpecCallback);
        });
    }

    function saveCurrentWifi() {
        var data = {'method':'set_app', 'app':{'wifi_param':null}};
        callAjax(data, null);
    }

    function startConnectWifi() {
        var data = {'method':'do_app', 'app':{'start_connect_wifi':null}};
        callAjax(data, null);
    }

    function stopConnectWifi() {
        var data = {'method':'do_app', 'app':{'stop_connect_wifi':null}};
        callAjax(data, null);
    }
})(jQuery);