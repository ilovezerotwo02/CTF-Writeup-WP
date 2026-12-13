(function($) {
    'use strict';

    /* 标识是否可进行密码设置方式更改 */
    var gDynEncryptUnAvailable = '0';
    var gDynEncryptAvailable = '1';

    /* 默认不可进行密码设置方式更改 */
    var gGuestDynEncrypt = gDynEncryptUnAvailable;

    /* 开放时长剩余时间,单位秒 */
    var gTimeLeft = 0;

    /*
     * 定时规则页面的规则名
     * '': 未命名,表示这是一条新添加的规则
     * 'guest_rule_2g_*': 表示这是一条现有的规则
     */
    var gRuleName = '';

    /* 定时规则数组 */
    var guestRuleArray  = []; //已有规则
    var ruleNameIdArray = []; //规则ID

    /* 定义密码自动更新时间选项，1、2、3分别表示每天、每周、每月 */
    var gUpdateDaily = '1';
    var gUpdateWeekly = '2';
    var gUpdateMonthly = '3';

    /* 定义密码设置方式选项，0、1分别表示手动和自动 */
    var gPwdSettingManual = '0';
    var gPwdSettingAuto = '1';

    /* 保存各个子页面数据 */
    var gUpdateMode    = gUpdateWeekly;
    var gPwdSettingMode  = gPwdSettingManual;
    var gSpeedUpload   = '0';
    var gSpeedDownload = '0';
    var gHour          = '0';
    var gTimeLimitType = "none"; //none, timeout, schedule

    /* 暂存后台获取的数据 */
    var gGuest2g;
    var gEncrypt2g;

    /* 打开访客网络获取初始数据 */
    var data = {
        'method':'get',
        'function':{
            'name':'new_module_spec'
        }
    };

    ready(callAjax(data), function(result) {
        if (result.error_code !== 0) {
            dialog({'content':l('error' + result.error_code), 'close':true}, null);
            return;
        }

        gGuestDynEncrypt = parseInt(result.function.new_module_spec.guest_dyn_encrypt, 10).toString();

        var data = {
            'method':'get',
            'guest_network':{
                'name':['guest_2g', 'guest_left_2g'],
                'table':'guest_rule_2g'
            }
        };

        if (gGuestDynEncrypt === gDynEncryptAvailable)
        {
            data.guest_network.name.push('dynamic_encrypt_2g');
        }

        callAjax(data, getNetDataCallback);
    });

    function getNetDataCallback(result)
    {
        if (result.error_code !== 0) {
            dialog({'content':l('error' + result.error_code), 'close':true}, null);
            return;
        }

        gGuest2g = result.guest_network.guest_2g;

        /* 访客网络开关 */
        var enable = gGuest2g.enable;
        if (enable === '1') {
            $('#guest_switch').val('on').slider('refresh');
        }

        /* 密码设置方式 */
        if (gGuestDynEncrypt === gDynEncryptAvailable)
        {
            gPwdSettingMode = parseInt(result.guest_network.dynamic_encrypt_2g.enable, 10).toString();
            loadDynEncryptUI();
            gEncrypt2g = result.guest_network.dynamic_encrypt_2g;

            switch (gPwdSettingMode){
                case gPwdSettingManual:
                    checkPwdSettingRadio(0);
                    $('#guest_pwd_setting_span').replaceText(l('pwd_setting_manual'));
                    break;
                case gPwdSettingAuto:
                    checkPwdSettingRadio(1);
                    $('#guest_pwd_setting_span').replaceText(l('pwd_setting_auto'));
                    break;
            }
        }

        /* SSID */
        $('#guest_ssid_input').val(decodeURIComponent(gGuest2g.ssid));

        /* Key */
        if (gGuestDynEncrypt === gDynEncryptAvailable && gPwdSettingMode === gPwdSettingAuto)
        {
            var key = (gEncrypt2g.key ? gEncrypt2g.key : "");

            $('#guest_key_input').val(decodeURIComponent(key));
        }
        else
        {
            var encrypt = gGuest2g.encrypt;
            if (encrypt === '1') {
                $('#guest_key_input').val(decodeURIComponent(gGuest2g.key));
            }
        }

        /* 如果拥有密码自动更新功能且选择开启 */
        if (gGuestDynEncrypt === gDynEncryptAvailable && gPwdSettingMode === gPwdSettingAuto)
        {
            gUpdateMode = parseInt(gEncrypt2g.update_mode, 10).toString();

            switch (gUpdateMode) {
                case gUpdateDaily:
                    checkUpdateRadio(0);
                    $('#guest_update_span').replaceText(l('update_daily'));
                    break;

                case gUpdateWeekly:
                    checkUpdateRadio(1);
                    $('#guest_update_span').replaceText(l('update_weekly'));
                    break;

                case gUpdateMonthly:
                    checkUpdateRadio(2);
                    $('#guest_update_span').replaceText(l('update_monthly'));
                    break;
            }
        }

        /* 上网速度限制 */
        gSpeedUpload = gGuest2g.upload;
        gSpeedDownload = gGuest2g.download;
        if ((gSpeedUpload !== '0') || (gSpeedDownload !== '0')) {
            $('#guest_speed_span').replaceText(l('restrict'));

            if (gSpeedUpload !== '0') {
                $('#guest_speed_upload_input').val(gSpeedUpload);
            }

            if (gSpeedDownload !== '0') {
                $('#guest_speed_download_input').val(gSpeedDownload);
            }
        }

        /* 上网时间限制 */
        var timeLimit = gGuest2g.time_limit;
        if (timeLimit === '1') {
            gTimeLimitType = gGuest2g.limit_type;
            switch (gTimeLimitType) {
                case 'timeout':
                    checkTimeRadio(1);
                    $('#guest_time_span').replaceText(l('fixed_time'));
                    break;

                case 'schedule':
                    checkTimeRadio(2);
                    $('#guest_time_span').replaceText(l('time_switch'));
                    break;
            }
        }

        gHour = (parseInt(gGuest2g.duration, 10) / 3600).toString();
        $('#fixed_time_input').val(gHour);

        /* 倒计时 */
        gTimeLeft = parseInt(result.guest_network.guest_left_2g.time_left, 10);
        showTimeLeft();

        /* 定时规则列表 */
        initGuestRuleList(result.guest_network.guest_rule_2g);

        /* 内网资源开关 */
        var accright = gGuest2g.accright;
        if (accright === '1') {
            $('#res_switch').val('on').slider('refresh');
        }
    }

    $(function() {
        /* 时间限制类型Radio切换 */
        $('input[name="radio_time_restrict"]').change(function() {
            radioTimeSwitch();
        });

        /* 重复周期选择 */
        $('input[name="guest_time_day_select"]').change(function() {
            showDaySelect();
        });

        /* 各保存和返回按钮点击事件 */
        $('#guest_page_pwd_setting_save').click(guestPwdSettingSave);

        $('#guest_page_pwd_setting_back').click(function() {
            $.mobile.changePage('#guest_page_main');
        });

        $('#guest_page_update_save').click(guestUpdateSave);

        $('#guest_page_update_back').click(function() {
            $.mobile.changePage('#guest_page_main');
        });

        $('#guest_page_main_save').click(guestSave);

        $('#guest_page_time_save').click(guestTimeSave);

        $('#guest_page_speed_save').click(guestSpeedSave);

        $('#guest_page_schedule_save').click(guestScheduleSave);

        $('#guest_page_speed_back').click(function () {
            $.mobile.changePage('#guest_page_main');
        });

        $('#guest_page_time_back').click(function() {
            $.mobile.changePage('#guest_page_main');
        });

        $('#guest_page_schedule_back').click(function() {
            $.mobile.changePage('#guest_page_time');
        });

        /* 定时规则列表项点击事件 */
        $('#guest_rule_list').on('click', 'div', function() {
            guestRuleListItemClick($(this));
        });

        /* 定时规则列表项删除按钮点击事件 */
        $('#guest_rule_list').on('click', 'img', function() {
            guestRuleListItemDelClick($(this));
        });

        /* 定时规则添加按钮点击事件 */
        $('#time_switch_div a').click(function() {
            restorePageSchedule();
            $.mobile.changePage('#guest_page_schedule');
        });

        /* 访客网络密码强度提示 */
        $('#guest_key_input').on('input', function() {
            var val = $(this).val();
            if (guestKeyValid(val)) {
                guestKeyStrength(val);
            }
        });

        /* 访客网络密码失去焦点时清除密码强度提示 */
        $('#guest_key_input').blur(function() {
            dismissError('guest_key_input');
        });

        $('li.with-unit input[type="number"]').each(function() {
            $(this).focus(function() {
                var thisObj = this;
                setTimeout(function(){
                    $(thisObj).attr('type','text');
                    }, 500);
            }).blur(function() {
                var val = $(this).val();
                var reg = /^\d*$/g;

                if (reg.test(val)) {
                    $(this).attr('type', 'number');
                }
            });
        });

        var pl = navigator.platform;
        if (pl.indexOf("iPhone") >= 0) {
            $('li input[type="time"]').each(function() {
                $(this).addClass('fix_position');
            });
        }
    });

    function loadDynEncryptUI()
    {
        if (gGuestDynEncrypt === gDynEncryptAvailable)
        {
            $('#guest_pwd_setting').attr('style', 'display:block');
        }
        else
        {
            $('#guest_pwd_setting').attr('style', 'display:none');
        }

        if (gGuestDynEncrypt === gDynEncryptAvailable && gPwdSettingMode === gPwdSettingAuto)
        {
            $('#guest_dyn_encrypt').attr('style', 'display:block');

            $('#guest_key_input').attr('readonly', 'readonly');

            $('#guest_key_input').attr('placeholder', '');
        }
        else
        {
            $('#guest_dyn_encrypt').attr('style', 'display:none');

            $('#guest_key_input').removeAttr('readonly');

            $('#guest_key_input').attr('placeholder', l('click_input'));
        }
    }

    function initGuestRuleList(ruleList) {
        $('#guest_rule_list').empty();

        for (var i = 0; i < ruleList.length; i++) {
            for (var key in ruleList[i]) {
                var rule = ruleList[i][key];
                rule.name = decodeURIComponent(key);
                guestRuleArray.push(rule);
                ruleNameIdArray.push(getIdFromName(rule.name))
                appendGuestRule(rule);
            }
        }
    }

    function showTimeLeft() {
        var hour = 0;
        var minute = 0;
        var result = '';

        var tmp = Math.ceil(gTimeLeft / 60);
        hour = parseInt(tmp / 60, 10);
        minute = parseInt(tmp % 60, 10);

        if (hour === 0 && minute === 0) {
            $('#left_time_span').text('');
            return;
        }

        if (hour > 0) {
            if (minute > 0) {
                result = hour + l('hour') + minute + l('minute') + l('after') + l('time_close');
            }
            else {
                result = hour + l('hour') + l('after') + l('time_close');
            }
        }
        else {
            result = minute + l('minute') + l('after') + l('time_close');
        }

        $('#left_time_span').text(result);

        setTimeout(getTimeLeft, 15000);
    }

    function showDaySelect() {
        var text = '';

        $('input[name="guest_time_day_select"]:checked').each(function () {
            switch ($(this).attr('id')) {
                case 'guest_time_mon':
                    text += l('mon');
                    break;

                case 'guest_time_tue':
                    text += l('tue');
                    break;

                case 'guest_time_wed':
                    text += l('wed');
                    break;

                case 'guest_time_thu':
                    text += l('thu');
                    break;

                case 'guest_time_fri':
                    text += l('fri');
                    break;

                case 'guest_time_sat':
                    text += l('sat');
                    break;

                case 'guest_time_sun':
                    text += l('sun');
                    break;
            }
        });

        $('#guest_day_select_tip').text(text);
    }

    /* 根据用户选择的更新周期显示相应的文本和界面 */
    function showPwdSettingModeText() {
        var obj = $('#guest_pwd_setting_span');

        switch (gPwdSettingMode) {
            case gPwdSettingManual:
                obj.replaceText(l('pwd_setting_manual'));
                selectManulPwdSettingMode();
                break;
            case gPwdSettingAuto:
                obj.replaceText(l('pwd_setting_auto'));
                selectAutoPwdSettingMode();
                break;
        }
    }

    function selectManulPwdSettingMode() {
        var encrypt = gGuest2g.encrypt;

        loadDynEncryptUI();

        if (encrypt === '1') {
             $('#guest_key_input').val(decodeURIComponent(gGuest2g.key));
        }
    }

    function selectAutoPwdSettingMode() {
        var key = (gEncrypt2g.key ? gEncrypt2g.key : "");
        var updateMode = parseInt(gEncrypt2g.update_mode, 10).toString();

        loadDynEncryptUI();

        $('#guest_key_input').val(decodeURIComponent(key));

        switch (updateMode) {
            case gUpdateDaily:
                checkUpdateRadio(0);
                $('#guest_update_span').replaceText(l('update_daily'));
                break;

            case gUpdateWeekly:
                checkUpdateRadio(1);
                $('#guest_update_span').replaceText(l('update_weekly'));
                break;

            case gUpdateMonthly:
                checkUpdateRadio(2);
                $('#guest_update_span').replaceText(l('update_monthly'));
                 break;
        }
    }

    /*
     * 根据用户选择的更新周期显示相应的文本
     * 1.每天
     * 2.每周
     * 3.每月
     */
    function showUpdateModeText() {
        var obj = $('#guest_update_span');

        switch (gUpdateMode) {
            case gUpdateDaily:
                obj.replaceText(l('update_daily'));
                break;

            case gUpdateWeekly:
                obj.replaceText(l('update_weekly'));
                break;

            case gUpdateMonthly:
                obj.replaceText(l('update_monthly'));
                break;
        }
    }
    /*
     * 根据用户选择的时间限制类型显示相应的文本
     * 1.无限制
     * 2.开放N小时
     * 3.定时开关
     */
    function showTimeRestrictText() {
        var obj = $('#guest_time_span');

        switch ($('input[name="radio_time_restrict"]:checked').attr('id')) {
            case 'radio_no_restrict':
                obj.replaceText(l('no_restrict'));
                break;

            case 'radio_fixed_time':
                obj.replaceText(l('fixed_time'));
                break;

            case 'radio_time_switch':
                obj.replaceText(l('time_switch'));
                break;
        }
    }

    function checkPwdSettingRadio(index){
        $('input[name="radio_pwd_setting_mode"]')[index].checked = true;
        $('input[name="radio_pwd_setting_mode"]').checkboxradio().checkboxradio('refresh');
    }

    /* 更改更新周期radio的选择状态 */
    function checkUpdateRadio(index) {
        $('input[name="radio_update_mode"]')[index].checked = true;
        $('input[name="radio_update_mode"]').checkboxradio().checkboxradio('refresh');
    }

    /* 更改时间限制radio的选择状态 */
    function checkTimeRadio(index) {
        $('input[name="radio_time_restrict"]')[index].checked = true;
        $('input[name="radio_time_restrict"]').checkboxradio().checkboxradio('refresh');

        radioTimeSwitch();
    }

    function guestKeyLengthValid(val) {
        if ((val.length > 0) && (val.length < 8)) {
            return false;
        }
        return true;
    }

    function guestKeyValid(val) {
        var reg = /^[\x20-\x7e]*$/g;
        return reg.test(val);
    }

    function guestKeyStrength(val) {
        var reg_1 = /[0-9]+/g;
        var reg_2 = /[a-z]+/ig;
        var reg_3 = /\W+/g;

        if (val.length >= 8) {
            var tip = l('guest_key_strength') + ':';
            var count = 0;

            if (reg_1.test(val)) {
                count++;
            }
            if (reg_2.test(val)) {
                count++;
            }
            if (reg_3.test(val)) {
                count++;
            }

            switch (count) {
                case 1:
                    if (val.length <= 12) {
                        tip += l('strength_weak');
                    }
                    else {
                        tip += l('strength_normal');
                    }
                    break;

                case 2:
                    if (val.length <= 12) {
                        tip += l('strength_normal');
                    }
                    else {
                        tip += l('strength_strong');
                    }
                    break;

                case 3:
                    tip += l('strength_strong');
                    break;
            }

            showError('guest_key_input', tip);
        }
        else {
            dismissError('guest_key_input');
        }
    }

    function guestSsidLengthValid(val) {
        if (val) {
            return true;
        }
        return false;
    }

    function guestTimeValid(val) {
        var reg = /^\d{2}:\d{2}$/g;
        if (!reg.test(val)) {
            return false;
        }

        var array = val.split(':');
        var hour = parseInt(array[0], 10);
        var min  = parseInt(array[1], 10);
        if ((hour >= 0) && (hour <= 23) && (min >= 0) && (min <= 59)) {
            return true;
        }
        else {
            return false;
        }
    }

    function guestTimeoutValid(val) {
        var reg = /^\d{1,2}$/g;
        if (!reg.test(val)) {
            return false;
        }

        if ((parseInt(val, 10) >= 0) && (parseInt(val, 10) <= 24)) {
            return true;
        }
        else {
            return false;
        }
    }

    function guestSpeedValid(val) {
        if (val === '') {
            return true;
        }

        var reg = /^\d{1,7}$/g;
        return reg.test(val);
    }

    function isTimeBefore(startTime, endTime) {
        var startArray = startTime.split(':');
        var endArray   = endTime.split(':');

        var startHour  = parseInt(startArray[0], 10);
        var startMin   = parseInt(startArray[1], 10);

        var endHour    = parseInt(endArray[0], 10);
        var endMin     = parseInt(endArray[1], 10);

        if (startHour < endHour)
        {
            return true;
        }
        else if ((startHour === endHour) && (startMin < endMin)) {
            return true;
        }
        else {
            return false;
        }
    }

    function radioTimeSwitch() {
        switch ($('input[name="radio_time_restrict"]:checked').attr('id')) {
            case 'radio_no_restrict':
                $('#fixed_time_div').addClass('hidden');
                $('#left_time_span').addClass('hidden');
                $('#time_switch_div').addClass('hidden');
                break;

            case 'radio_fixed_time':
                $('#fixed_time_div').removeClass('hidden');
                $('#left_time_span').removeClass('hidden');
                $('#time_switch_div').addClass('hidden');
                break;

            case 'radio_time_switch':
                $('#fixed_time_div').addClass('hidden');
                $('#left_time_span').addClass('hidden');
                $('#time_switch_div').removeClass('hidden');
                break;
        }
    }

    /* 访客网络主页面保存按钮点击时触发 */
    function guestSave() {
        //检查SSID是否为空
        var ssid = $('#guest_ssid_input').val();
        if (!guestSsidLengthValid(ssid)) {
            dialog({
                content:l('guest_ssid_empty_tip'),
                close:true,
            }, null);
            return;
        }

        //检查密码长度
        var key = $('#guest_key_input').val();
        if (!guestKeyLengthValid(key)) {
            dialog({
                content:l('guest_key_length_invalid_tip'),
                close:true,
            }, null);
            return;
        }

        //检查密码是否含有非法字符
        if (!guestKeyValid(key)) {
            dialog({
                content:l('guest_key_invalid_tip'),
                close:true,
            }, null);
            return;
        }

        //SSID是否包含非英文字符
        var enable = $('#guest_switch').val();
        var reg = /[^\x20-\x7e]+/g;
        if (reg.test($('#guest_ssid_input').val()) && enable == 'on') {
            dialog({
                content:l('guest_ssid_include_chinese_tip'),
                close:false,
                buttongroup:{
                    left:l('cancel'),
                    right:l('save')
                }
            }, function(answer) {
                if (answer === true) {
                    guestMainSave();
                }
            });
        }
        else {
            guestMainSave();
        }
    }

    function guestMainSave() {
        /* 访客网络开关 */
        var enable = '0';
        switch ($('#guest_switch').val()) {
            case 'off':
                enable = '0';
                break;
            case 'on':
                enable = '1';
                break;
        }

        /* 密码设置选项 */
        var pwdSettingEnable = (gPwdSettingMode === gPwdSettingManual ? gPwdSettingManual : gPwdSettingAuto);

        /* SSID */
        var ssid = $('#guest_ssid_input').val();

        /* Key */
        var encrypt = '1';
        var key = $('#guest_key_input').val();
        if (key === '') {
            encrypt = '0';
        }

        /* 内网资源开关 */
        var accright = '0';
        switch ($('#res_switch').val()) {
            case 'off':
                accright = '0';
                break;

            case 'on':
                accright = '1';
                break;
        }

        /* 上网时间限制 */
        var timeLimit = '0';
        if (gTimeLimitType !== 'none') {
            timeLimit = '1';
        }

        /* 开放时长 */
        var duration = (parseInt(gHour, 10) * 3600).toString();

        var data = {
            'method':'set',
            'guest_network':{
                'guest_2g':{
                    'enable':enable,
                    'ssid':encodeURIComponent(ssid),
                    'encrypt':encrypt,
                    'accright':accright,
                    'time_limit':timeLimit,
                    'upload':gSpeedUpload,
                    'download':gSpeedDownload
                }
            }
        };

        if (gGuestDynEncrypt === gDynEncryptAvailable) {
            data.guest_network.dynamic_encrypt_2g = {'enable':pwdSettingEnable};
        }

        if (gPwdSettingMode === gPwdSettingAuto) {
            data.guest_network.dynamic_encrypt_2g.update_mode = gUpdateMode;
        } else {
            if (encrypt === '1') {
                data.guest_network.guest_2g.key = encodeURIComponent(key);
            }
        }

        if (timeLimit === '1') {
            data.guest_network.guest_2g.limit_type = gTimeLimitType;

            if (gTimeLimitType === 'timeout') {
                data.guest_network.guest_2g.duration = duration;
            }
        }

        loading(l('is_saving'), false);
        callAjax(data, function(result) {
            dismissLoading();
            if (result.error_code !== 0) {
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }

            plugin_quit();
        });
    }

    function guestPwdSettingSave() {
        var id = $('input[name="radio_pwd_setting_mode"]:checked').attr('id');

        switch (id) {
            case 'radio_pwd_setting_manual':
                gPwdSettingMode = gPwdSettingManual;
                break;
            case 'radio_pwd_setting_auto':
                gPwdSettingMode = gPwdSettingAuto;
                break;
        }

        showPwdSettingModeText();
        $.mobile.changePage('#guest_page_main');
    }

    /*
     * 密码更新周期页面保存按钮点击时触发
     */
    function guestUpdateSave() {
        var id = $('input[name="radio_update_mode"]:checked').attr('id');

        switch (id) {
            case 'radio_update_daily':
                gUpdateMode = gUpdateDaily;
                break;

            case 'radio_update_weekly':
                gUpdateMode = gUpdateWeekly;
                break;

            case 'radio_update_monthly':
                gUpdateMode = gUpdateMonthly;
                break;
        }

        showUpdateModeText();
        $.mobile.changePage('#guest_page_main');
    }

    /*
     * 时间限制页面保存按钮点击时触发
     */
    function guestTimeSave() {
        var id = $('input[name="radio_time_restrict"]:checked').attr('id');
        var hour = $('#fixed_time_input').val();

        //检查时长是否合法
        if ((id === 'radio_fixed_time') && (!guestTimeoutValid(hour))) {
            dialog({
                content:l('guest_timeout_invalid_tip'),
                close:true,
            }, null);
            return;
        }

        switch (id) {
            case 'radio_no_restrict':
                gTimeLimitType = 'none';
                break;

            case 'radio_fixed_time':
                gTimeLimitType = 'timeout';
                if (hour === '') {
                    gHour = '0';
                }
                else {
                    gHour = hour;
                }
                break;

            case 'radio_time_switch':
                gTimeLimitType = 'schedule';
                break;
        }

        showTimeRestrictText();
        $.mobile.changePage('#guest_page_main');
    }

    /*
     * 上网速度限制页面保存按钮点击时触发
     */
    function guestSpeedSave() {
        var upload = $('#guest_speed_upload_input').val();
        var download = $('#guest_speed_download_input').val();

        //检查上网速度是否合法
        if ((!guestSpeedValid(upload)) || (!guestSpeedValid(download))) {
            $('#guest_speed_upload_input').attr('type', 'number');
            $('#guest_speed_download_input').attr('type', 'number');

            dialog({
                content:l('guest_speed_invalid_tip'),
                close:true,
            }, null);
            return;
        }

        gSpeedUpload = upload;
        gSpeedDownload = download;

        if (gSpeedUpload === '') {
            gSpeedUpload = '0';
        }
        if (gSpeedDownload === '') {
            gSpeedDownload = '0';
        }

        var obj = $('#guest_speed_span');
        if ((gSpeedUpload === '0') && (gSpeedDownload === '0')) {
            obj.replaceText(l('no_restrict'));
        }
        else {
            obj.replaceText(l('restrict'));
        }

        $.mobile.changePage('#guest_page_main');
    }

    /*
     * 定时开关页面保存按钮点击时触发
     */
    function guestScheduleSave() {
        var startTime = $('#guest_time_start_input').val();
        var endTime   = $('#guest_time_end_input').val();

        //检查开始时间是否为空
        if (startTime === '') {
            dialog({
                content:l('guest_schedule_start_time_empty_tip'),
                close:true,
            }, null);
            return;
        }

        //检查结束时间是否为空
        if (endTime === '') {
            dialog({
                content:l('guest_schedule_end_time_empty_tip'),
                close:true,
            }, null);
            return;
        }

        //检查时间格式是否合法
        if ((!guestTimeValid(startTime)) || (!guestTimeValid(endTime))) {
            dialog({
                content:l('guest_time_invalid_tip'),
                close:true,
            }, null);
            return;
        }

        //检查开始时间是否早于结束时间
        if (!isTimeBefore(startTime, endTime)) {
            dialog({
                content:l('guest_time_start_after_end_tip'),
                close:true,
            }, null);
            return;
        }

        var guestRule = {};
        guestRule.start_time = $('#guest_time_start_input').val();
        guestRule.end_time = $('#guest_time_end_input').val();

        guestRule.mon = '0';
        guestRule.tue = '0';
        guestRule.wed = '0';
        guestRule.thu = '0';
        guestRule.fri = '0';
        guestRule.sat = '0';
        guestRule.sun = '0';

        $('input[name="guest_time_day_select"]:checked').each(function () {
            switch ($(this).attr('id')) {
                case 'guest_time_mon':
                    guestRule.mon = '1';
                    break;

                case 'guest_time_tue':
                    guestRule.tue = '1';
                    break;

                case 'guest_time_wed':
                    guestRule.wed = '1';
                    break;

                case 'guest_time_thu':
                    guestRule.thu = '1';
                    break;

                case 'guest_time_fri':
                    guestRule.fri = '1';
                    break;

                case 'guest_time_sat':
                    guestRule.sat = '1';
                    break;

                case 'guest_time_sun':
                    guestRule.sun = '1';
                    break;
            }
        });

        //检查重复周期是否为空
        if ((guestRule.mon === '0')
                && (guestRule.tue === '0')
                && (guestRule.wed === '0')
                && (guestRule.thu === '0')
                && (guestRule.fri === '0')
                && (guestRule.sat === '0')
                && (guestRule.sun === '0')) {
            dialog({
                content:l('guest_schedule_day_empty_tip'),
                close:true,
            }, null);
            return;
        }

        //根据gRuleName来判断当前是新增规则还是修改现有规则
        if (gRuleName === '') {
            //添加一条新的规则
            addRule(guestRule);
        }
        else {
            //修改一条现有规则
            guestRule.name = gRuleName;
            modifyRule(guestRule);
        }

        $.mobile.changePage('#guest_page_time');
    }

    function guestRuleListItemClick(obj) {
        var rule = findRuleByName(obj.children('b').text());
        if (rule === null) {
            return;
        }

        //标志编辑的是哪条规则
        gRuleName = rule.name;

        //初始化规则编辑页面
        $('#guest_time_start_input').val(unescape(rule.start_time));
        $('#guest_time_end_input').val(unescape(rule.end_time));

        var val = false;

        if (rule.mon === '1') {
            val = true;
        }
        else {
            val = false;
        }
        $('#guest_time_mon').prop('checked', val).checkboxradio().checkboxradio('refresh');

        if (rule.tue === '1') {
            val = true;
        }
        else {
            val = false;
        }
        $('#guest_time_tue').prop('checked', val).checkboxradio().checkboxradio('refresh');

        if (rule.wed === '1') {
            val = true;
        }
        else {
            val = false;
        }
        $('#guest_time_wed').prop('checked', val).checkboxradio().checkboxradio('refresh');

        if (rule.thu === '1') {
            val = true;
        }
        else {
            val = false;
        }
        $('#guest_time_thu').prop('checked', val).checkboxradio().checkboxradio('refresh');

        if (rule.fri === '1') {
            val = true;
        }
        else {
            val = false;
        }
        $('#guest_time_fri').prop('checked', val).checkboxradio().checkboxradio('refresh');

        if (rule.sat === '1') {
            val = true;
        }
        else {
            val = false;
        }
        $('#guest_time_sat').prop('checked', val).checkboxradio().checkboxradio('refresh');

        if (rule.sun === '1') {
            val = true;
        }
        else {
            val = false;
        }
        $('#guest_time_sun').prop('checked', val).checkboxradio().checkboxradio('refresh');

        showDaySelect();
        $.mobile.changePage('#guest_page_schedule');
    }

    function guestRuleListItemDelClick(obj) {
        dialog({
            content:l('guest_rule_del_confirm_tip'),
            close:false,
            buttongroup:{
                left:l('cancel'),
                right:l('ok')
            }
        }, function(answer) {
            if (answer) {
                var rule = {};
                rule.name = obj.prev().children('b').text();
                delRule(rule);
                obj.parent().remove();
            }
        });
    }

    function appendGuestRule(rule) {
        var ruleList = {'list':[]};
        var day = '';
        if (rule.mon === '1') {
            day += l('mon');
        }
        if (rule.tue === '1') {
            day += l('tue');
        }
        if (rule.wed === '1') {
            day += l('wed');
        }
        if (rule.thu === '1') {
            day += l('thu');
        }
        if (rule.fri === '1') {
            day += l('fri');
        }
        if (rule.sat === '1') {
            day += l('sat');
        }
        if (rule.sun === '1') {
            day += l('sun');
        }

        var time = unescape(rule.start_time) + l('time_open') + '/' + unescape(rule.end_time) + l('time_close');
        ruleList.list.push(
                {
                    'name':rule.name,
                    'time':time,
                    'day':day
                });

        $('#guest_rule_list').render('guest_rule_list_template', ruleList).trigger('create');
    }

    function addRule(rule) {
        var id = findValidNameId();
        var name = 'guest_rule_2g_' + id;
        rule.name = name;

        var data = {
            'method':'add',
            'guest_network':{
                'name':rule.name,
                'table':'guest_rule_2g',
                'para':{
                    'name':encodeURIComponent(l('guest_rule_default_name')),
                    'mon':rule.mon,
                    'tue':rule.tue,
                    'wed':rule.wed,
                    'thu':rule.thu,
                    'fri':rule.fri,
                    'sat':rule.sat,
                    'sun':rule.sun,
                    'start_time':encodeURIComponent(rule.start_time),
                    'end_time':encodeURIComponent(rule.end_time)
                }
            }
        };

        callAjax(data, function(result) {
            if (result.error_code !== 0) {
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }

            guestRuleArray.push(rule);
            ruleNameIdArray.push(id);
            appendGuestRule(rule);
        });
    }

    function modifyRule(rule) {
        var index = 0;
        if ((index = ruleIndexOf(rule, guestRuleArray)) !== -1) {
            var data = {'method':'set', 'guest_network':{}};
            data.guest_network[rule.name] = {
                'mon':rule.mon,
                'tue':rule.tue,
                'wed':rule.wed,
                'thu':rule.thu,
                'fri':rule.fri,
                'sat':rule.sat,
                'sun':rule.sun,
                'start_time':encodeURIComponent(rule.start_time),
                'end_time': encodeURIComponent(rule.end_time)
            };

            callAjax(data, function(result) {
                if (result.error_code !== 0) {
                    dialog({'content':l('error' + result.error_code), 'close':true}, null);
                    return;
                }

                guestRuleArray[index].start_time = rule.start_time;
                guestRuleArray[index].end_time = rule.end_time;
                guestRuleArray[index].mon = rule.mon;
                guestRuleArray[index].tue = rule.tue;
                guestRuleArray[index].wed = rule.wed;
                guestRuleArray[index].thu = rule.thu;
                guestRuleArray[index].fri = rule.fri;
                guestRuleArray[index].sat = rule.sat;
                guestRuleArray[index].sun = rule.sun;

                refreshRuleListItem(rule);
            });
        }
    }

    function delRule(rule) {
        var index = 0;

        if ((index = ruleIndexOf(rule, guestRuleArray)) !== -1) {
            var data = {
                'method':'delete',
                'guest_network':{
                    'name':rule.name
                }
            };

            callAjax(data, function(result) {
                if (result.error_code !== 0) {
                    dialog({'content':l('error' + result.error_code), 'close':true}, null);
                    return;
                }

                guestRuleArray.splice(index, 1);

                var id = getIdFromName(rule.name);
                if ((index = idIndexOf(id, ruleNameIdArray)) !== -1) {
                    ruleNameIdArray.splice(index, 1);
                }
            });
        }
    }

    /*
     * 查找规则的可用id
     * id递增，如果不存在于已有id数组中，则是可用id
     */
    function findValidNameId() {
        var id = 0;
        while ($.inArray(id, ruleNameIdArray) !== -1) {
            id++;
        }

        return id;
    }

    /*
     * 查找规则是否在列表中，
     * 如果在列表中，则返回下标，
     * 否则返回 -1
     */
    function ruleIndexOf(rule, array) {
        for (var index = 0; index < array.length; index++) {
            if (rule.name === array[index].name) {
                return index;
            }
        }

        return -1;
    }

    function idIndexOf(id, array) {
        for (var index = 0; index < array.length; index++) {
            if (array[index] === id) {
                return index;
            }
        }

        return -1;
    }

    function getIdFromName(str) {
        var startIndex = str.lastIndexOf('_');
        var id = str.substring(startIndex + 1);
        return parseInt(id, 10);
    }

    function findRuleByName(name) {
        for (var i = 0; i < guestRuleArray.length; i++) {
            if (guestRuleArray[i].name === name) {
                return guestRuleArray[i];
            }
        }

        return null;
    }

    function restorePageSchedule() {
        gRuleName = '';
        $('#guest_time_start_input').val('');
        $('#guest_time_end_input').val('');
        $('input[name="guest_time_day_select"]').prop('checked', true).checkboxradio().checkboxradio('refresh');
        showDaySelect();
    }

    function refreshRuleListItem(rule) {
        $('#guest_rule_list').children('li').each(function() {
            if ($(this).children('div').children('b').text() === rule.name) {
                var day = '';
                if (rule.mon === '1') {
                    day += l('mon');
                }
                if (rule.tue === '1') {
                    day += l('tue');
                }
                if (rule.wed === '1') {
                    day += l('wed');
                }
                if (rule.thu === '1') {
                    day += l('thu');
                }
                if (rule.fri === '1') {
                    day += l('fri');
                }
                if (rule.sat === '1') {
                    day += l('sat');
                }
                if (rule.sun === '1') {
                    day += l('sun');
                }

                var time = rule.start_time + l('time_open') + '/' + rule.end_time + l('time_close');

                $(this).children('div').children('span').eq(0).text(time);
                $(this).children('div').children('span').eq(1).text(day);
            }
        });
    }

    function getTimeLeft() {
        var data = {
            'method':'get',
            'guest_network':{
                'name':'guest_left_2g'
            }
        };
        callAjax(data, function(result) {
            if (result.error_code !== 0) {
                dialog({'content':l('error' + result.error_code), 'close':true}, null);
                return;
            }

            gTimeLeft = parseInt(result.guest_network.guest_left_2g.time_left, 10);
            showTimeLeft();
        });
    }
})(jQuery);
