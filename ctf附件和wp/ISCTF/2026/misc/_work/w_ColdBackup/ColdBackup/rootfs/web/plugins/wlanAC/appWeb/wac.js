(function($) {
    'use strict';

	var gEnable = false;
	var whitelist = [];
	var showWlList = [];	/* 需要显示出来的白名单列表 */
	var staShowList = []; /* 要选择的设备列表 */
	var selectedList = []; /* 已选择要添加到白名单的设备列表 */
	var wlIndexPool = [];
	var onlineHostArray = [];
	var curHostMac = "";
	var addSelIndex = 0;
	var IS_CUR_HOST = "1";
	var editCurHost = false;
	var MAX_WHITELIST_NUM = 64;
	var EMPTY_MAC_STR = "11-11-11-11-11-11"; /* 随机 */
	var itemCurHost = {'name':'', 'mac':'', 'ip':'','other':'', 'is_host':false};
	var MacBrands = {};
	var SWITCH_ON  = '1';
	var SWITCH_OFF = '0';

	//init data
	ready(callAjax({'hosts_info':{'table': 'online_host'},'function': {'name':'new_module_spec'},'wlan_access':{'name':'config'},'method':'get'}), function (res){
		if (res.error_code !== 0) {
			dialog({'content':l('error' + res.error_code), 'close':true}, null);
			return;
		}

		gEnable = res.wlan_access.config.enable === SWITCH_ON;
		if (gEnable === false) {
            $('#wac_switch').slider({'disabled': false}).val('off').slider('refresh').trigger('change');
		} else {
            $('#wac_switch').slider({'disabled': false}).val('on').slider('refresh').trigger('change');
		}

		var moduleSpec = res.function.new_module_spec;
		var num2g = moduleSpec.host_num_2g || 0;
		var num5g = moduleSpec.host_num_5g || 0;
        var num5g1 = moduleSpec.host_num_5g_1 || 0;
        var num5g4 = moduleSpec.host_num_5g_4 || 0;

        var hostnameMaxLen;
        hostnameMaxLen = moduleSpec.hostname_max_len || 31;
        $('#edit_name').attr('maxlength', hostnameMaxLen);
        $('#add_name').attr('maxlength', hostnameMaxLen);

		// 初始化带机量
		// 旧版本固件不支持通过module_spec获取带机量
		// 因此，需要注意插件不再兼容旧版本固件
        MAX_WHITELIST_NUM = parseInt(num2g) + parseInt(num5g) + parseInt(num5g1) + parseInt(num5g4);
		curHostMac = EMPTY_MAC_STR;

		refreshOnlineHost(res);
		refreshWhiteList();

        // 现在绑定保存事件
        $('#main_save').removeAttr('disabled').click(saveCfg);
	});

	//init func
    $(function() {
        $('#wac_switch').change(function() {
            var val = $(this).val();
            if (val === 'on') {
                $('.wac-switch-area').show();
				$('.wac-switch-area-info').hide();
            }
            else if (val === 'off') {
				$('.wac-switch-area-info').show();
                $('.wac-switch-area').hide();
            }
        });

        $('#wac_switch').slider({'disabled': true});
        $('#main_save').attr('disabled', 'disabled');

		$('#man_add').click(manAddWlItem);
		$('#scan_add').click(scanAddWlItem);
		$('#sta_save_confirm').click(clickSelConfirm);
		$('#scan_refresh').click(scanAddWlItem);
		$('#edit_save').click(saveWlEdit);
		$('#add_save').click(saveWLAdd);
		$('#edit_back').click(function(){
			$.mobile.changePage('#main_page');
		});
		$('#add_back').click(function(){
			$.mobile.changePage('#main_page');
		});

		//get mac-brand object
		callAjax({app:{name:'brand_mac'}, method:'get_app'}, function (res){
			if (res.error_code !== 0) {
				return;
			}

			if (null != res.brand_mac && undefined != res.brand_mac){
				MacBrands = res.brand_mac;
			}
		});
    });

	/* 刷新在线主机列表 */
	function refreshOnlineHost(res){

		if (res.error_code !== 0) {
			dialog({'content':l('error' + res.error_code), 'close':true}, null);
			return;
		}

		var online_host = res.hosts_info.online_host;
		onlineHostArray.length = 0;
		for (var i = 0; i < online_host.length; i++){
			for (var key in online_host[i]){
				//手机端的当前管理设备必然是无线设备
				if ((online_host[i][key].is_cur_host === IS_CUR_HOST)){
					curHostMac = online_host[i][key].mac.toUpperCase();
				}

				if ((online_host[i][key].type === "1")){
					var ite = {};
					ite["mac"] = online_host[i][key].mac.toUpperCase();
                    ite["name"] = decodeURIComponent(online_host[i][key].hostname);
                    ite["name"] = (ite["name"] === '' || ite["name"] === '-') ? l('non_name') : ite["name"];
					onlineHostArray.push(ite);
				}
			}
		}
	}

	/* 保存配置 */
    function saveCfg() {

		var stu = (($("#wac_switch").val() === "on") ? SWITCH_ON : SWITCH_OFF);
		if ((stu === SWITCH_ON && gEnable === true) || (stu === SWITCH_OFF && gEnable === false)){
            plugin_quit();
		}

		loading(l('saving'));
		callAjax({'method':'get', 'hosts_info':{'table': 'online_host'}}, function (res){
			refreshOnlineHost(res);
			if (stu === SWITCH_ON){
				for (var i = 0; i < onlineHostArray.length; i++){
					if (false === isInWl(onlineHostArray[i].mac)){
						dismissLoading();
						openLoginStaList();
						return;
					}
				}

				/* 如果白名单为空，则提醒用户所有设备将无法连接至主人网络 */
				if (0 === whitelist.length){
					dismissLoading();
					dialog({'content': l('white_list_empty_warn'), 'buttongroup' : {'left': l('cancel'), 'right' : l('confirm')}}, function(curResult) {
						if (curResult){
							loading(l('saving'));
							setSwitcher(plugin_quit);
						}
					});
				}
				else {
					setSwitcher(plugin_quit);
				}
			} else {
				setSwitcher(plugin_quit);
			}
		});
    }

	/* 更新白名单 */
	function refreshWhiteList() {

		/* 获取白名单数据 */
		callAjax({'wlan_access':{'get_white_list':{}},'method':'do'}, function (res){
			dismissLoading();
			if (res.error_code !== 0) {
				dialog({'content':l('error' + res.error_code), 'close':true}, null);
				return;
			}

			whitelist = res.wlan_access.white_list;
			freshWlWindow();
		});
    }

	/* 进入白名单界面并刷新 */
	function freshWlWindow() {

		var staMame, staMac, staHost, i;
		var curIt = null;
		if (whitelist.length > 0) {
			wlIndexPool.length = 0;
			showWlList.length = 0;
			for (var i = 0; i < whitelist.length; i++) {
				for (var key in whitelist[i]) {
					var it = {};
                    staMame = decodeURIComponent(whitelist[i][key].name);
                    staMame = (staMame === '' || staMame === '-') ? l('non_name') : staMame;
					staMac = whitelist[i][key].mac.toUpperCase();
					staHost = (staMac === curHostMac ? l('is_host_text') : "");
					it = {'id': key, 'name': staMame, 'mac': staMac, 'host': staHost};
					wlIndexPool.push(key);
					if (staMac === curHostMac){
						curIt = it;
						break;
					}
					showWlList.unshift(it);
				}
			}

			if (curIt !== null){
				showWlList.unshift(curIt);
			}

			$('#whitelist_item').empty();
			$('#blank_div').removeClass("hidden");
			for (var i = 0; i < showWlList.length; i++) {
				$('#whitelist_item').render('whitelist_item_template', showWlList[i]);
				itemClickRegister(showWlList[i]['id'], showWlList[i]['mac']);
			}
		} else {
			showWlList.length = 0;
			$('#whitelist_item').empty();
			$('#blank_div').addClass("hidden");
		}

		$.mobile.changePage('#main_page');
	}

	function itemClickRegister(key, mac){

		$('#' + key).click(function(){editWlItem(key);});
		$('#' + key + '_img').click(function(){confirmDelWlItem(key, mac);});
	}

	/* 获取新的条目KEY值 */
	function getNewWlKey(){

		var newKey, newId = 1;
		for (newId; newId < 99999999 ; newId++) {
			if($.inArray(('white_list_' + newId), wlIndexPool) == -1) {
				newKey = 'white_list_' + newId;
				wlIndexPool.push(newKey);
				break;
			}
		}
		return newKey;
	}

	function isInWl(mac){
		for (var i = 0; i < showWlList.length; i++){
			/* 必须保证其大小写一致 */
			if (mac.toUpperCase() === showWlList[i].mac.toUpperCase()){
				return true;
			}
		}
		return false;
	}

	/* 编辑某个白名单条目 */
	function editWlItem(key){

		var name = $('#' + key + '_name').text();
		var mac = $('#' + key + '_mac').text();
		if (mac === (curHostMac + l('is_host_text'))){
			editCurHost = true;
			mac = curHostMac;
		} else {
			editCurHost = false;
		}

		$('#edit_name').val(name);
		$('#edit_mac').val(mac);
		$('#edit_page_ul').children(':first-child').attr('id', key);

		$.mobile.changePage('#edit_page');
	}

	/* 手动添加白名单条目 */
	function manAddWlItem(){
		if (showWlList.length >= MAX_WHITELIST_NUM){
			dialog({'content': l('item_full'),'close': true});
			return;
		}

        $('#add_name').val("");
        $('#add_mac').val("");

		$.mobile.changePage('#add_page');
	}

	/* 删除某一项白名单条目 */
	function confirmDelWlItem(key, mac) {

		dialog({'content': l('delete_warn'), 'buttongroup' : {'left': l('cancel'), 'right' : l('confirm')}}, function(res){
			if (res) {
				if (mac === curHostMac && gEnable === true) {
					/* 提醒不要删除本机号码 */
					dialog({'content': l('delete_curHost_warn'), 'buttongroup' : {'left': l('cancel'), 'right' : l('confirm')}}, function(curResult) {
						if (curResult){
							deleteWlItem(key, true);
						}
					});
				} else {
					deleteWlItem(key, false);
				}
			}
		});
	}

	/* 删除某一个条目 */
	function deleteWlItem(key, loseConnect){

		loading(l('deleting'));
		callAjax({'method': 'delete','wlan_access': {'name' : [key]}}, function(res){
			if (res.error_code === 0){
				refreshWhiteList();
			} else {
				dismissLoading();
				dialog({'content' : l('error' + res.error_code), 'close' : true});
			}
		});

		if (loseConnect){ /* 删除本机的话不显示进度条. */
			dismissLoading();
			dialog({'content':l('lose_connect'), 'close':true});
		}
	}

	/* 保存修改条目. */
	function saveWlEdit(){

		var edit_name = $('#edit_name').val();
		var edit_mac = ($('#edit_mac').val()).toUpperCase();
		var edit_id = $('#edit_page_ul').children(':first-child').attr('id');
		var mac_exited = false;
		var reqData = {};
		var reqWlData = {};

		if (is_mac(edit_mac) !== true){
			dialog({'content': l('mac_invalid'), 'close':true});
			return;
		}

		if (edit_name.length < 1){
			dialog({'content': l('name_empty'),'close': true});
			return;
		}

		if (edit_name.replace(/^\s+|\s+$/g,"") === ""){
			dialog({'content': l('name_bank'),'close': true});
			return;
		}

		edit_name = edit_name.replace(/^\s+|\s+$/g,"");
		for (var i = 0; i < showWlList.length; i++){
			if (showWlList[i].mac.toUpperCase() === edit_mac.toUpperCase()){
				if (showWlList[i].id !== edit_id){
					dialog({'content': l('mac_exited'), 'close': true});
					return;
				}
			}
		}

		if (edit_name === l('non_name')){
			edit_name = "";
		}

		if (edit_name !== ""){
			edit_name = encodeURIComponent(edit_name);
		}

		reqData['method'] = "set";
		reqWlData[edit_id] = {'name': edit_name,'mac': edit_mac};
		reqData['wlan_access'] = reqWlData;

		if (edit_mac !== curHostMac && editCurHost === true){
			dialog({'content':l('edit_cur_mac'), 'buttongroup':{'left': l('cancel'), 'right': l('confirm')}, 'close': true}, function(res){
				if (res){
					loading(l('saving'));
					callAjax(reqData, function(res){
						if (res.error_code !== 0){
							dismissLoading();
							dialog({content: l('error' + res.error_code), close: true});
							return;
						}
						refreshWhiteList(); /* 重新加载数据 */
					});
					dialog({'content':l('lose_connect'), 'close':true});
				}
			});
		} else {
			loading(l('saving'));
			callAjax(reqData, function(res){
				if (res.error_code !== 0){
					dismissLoading();
					dialog({content: l('error' + res.error_code), close: true});
					return;
				}
				refreshWhiteList(); /* 重新加载数据 */
			});
		}
	}

	/* 手动添加保存 */
	function saveWLAdd(){

		var add_name = $('#add_name').val();
		var add_mac = ($('#add_mac').val()).toUpperCase();
		var add_key;
		var reqData = {};

		if (is_mac(add_mac) !== true || add_mac === ""){
			dialog({'content': l('mac_invalid'), 'close':true});
			return;
		}

		if (isInWl(add_mac) === true){
			dialog({'content' : l('mac_exited'), 'close' : true});
			return;
		}

		if (showWlList.length >= MAX_WHITELIST_NUM){
			dialog({'content': l('item_full'),'close': true});
			return;
		}

		if (add_name.length < 1){
			dialog({'content': l('name_empty'),'close': true});
			return;
		}

		if (add_name.replace(/^\s+|\s+$/g,"") === ""){
			dialog({'content': l('name_bank'),'close': true});
			return;
		}

		add_name = add_name.replace(/^\s+|\s+$/g,"");/* 去掉前后空格 */
		add_name = encodeURIComponent(add_name);
		add_key = getNewWlKey();
		reqData = {'method':'add', 'wlan_access':{'table':'white_list', 'name':add_key, 'para':{'name':add_name, 'mac':add_mac}}};
		loading(l('saving'));
		callAjax(reqData, function(res){
			if (res.error_code !== 0){
				dismissLoading();
				dialog({content: l('error' + res.error_code), close: true});
				return;
			}
			refreshWhiteList();
		});
	}

	/* 从列表里选择添加. */
	function scanAddWlItem(){
		if (false === gEnable){
			openLoginStaList();	//已连接设备列表.
		} else {
			openBlockedStaList(); // 已阻止设备列表.
		}
	}

	/* 打开已连设备列表选择框. */
	function openLoginStaList(){

		if (showWlList.length >= MAX_WHITELIST_NUM){
			dialog({'content': l('item_full'),'close': true});
			return;
		}
		loading(l('sta_loading'));
		/* get connected sta num */
		callAjax({'method': 'get', 'wlan_access':{'name':'connected_num'}}, function(res){
			if (res.error_code !== 0){
				dismissLoading();
				dialog({'content' : l('error' + res.error_code), 'close' : true});
				return;
			}
			var staNum = res.wlan_access.connected_num;
			var host2gNum = (null === staNum['2g']) ? 0 : parseInt(staNum['2g']);
			var host5gNum = (null === staNum['5g']) ? 0 : parseInt(staNum['5g']);
			var getSta = {};
			staShowList.length = 0;

			if (host2gNum > 0){
				var index = {};
				index["index_start"] = 0;
				index["index_end"] = host2gNum - 1;
				getSta["get_2g_sta"] = index;
			}

			if (host5gNum > 0){
				var index = {};
				index["index_start"] = 0;
				index["index_end"] = host5gNum - 1;
				getSta["get_5g_sta"] = index;
			}

			if (host2gNum > 0 || host5gNum > 0){
				callAjax({'method':'do', 'wlan_access':getSta}, function(res){
					dismissLoading();
					if (res.error_code !== 0){
						dialog({'content' : l('error' + res.error_code), 'close' : true});
						return;
					}
					addStaList(res["get_2g_sta"]);
					addStaList(res["get_5g_sta"]);
					showSelList();
				});
			} else {
				dismissLoading();
				showSelList();
			}
		});
	}

	/* 打开阻止设备列表选择框. */
	function openBlockedStaList(){

		if (showWlList.length >= MAX_WHITELIST_NUM){
			dialog({'content': l('item_full'),'close': true});
			return;
		}

		loading(l('sta_loading'));
		callAjax({'method': 'get', 'wlan_access':{'table':'block_list'}}, function(res){
			dismissLoading();
			if (res.error_code !== 0){
				dialog({'content' : l('error' + res.error_code), 'close' : true});
				return;
			}

			staShowList.length = 0;
			var blockedList = res.wlan_access.block_list;
			for (var i = 0; i < blockedList.length; i++){
				for (var key in blockedList[i]){
					var ite = {'name':'', 'mac':'', 'ip':'', 'interval':'', 'is_host':false};
					ite.mac = blockedList[i][key].mac.toUpperCase();
					var brand = brandSearch(ite.mac);
					if (brand != ""){
						ite.brand = brand +" | ";
					}
					var tim = parseInt(blockedList[i][key].interval);
					if (tim >= 86400){
						ite.interval = l("connect_time") + String(parseInt(tim/86400))+l("before_day");
					}else if (tim >= 3600){
						ite.interval = l("connect_time") + String(parseInt(tim/3600))+l("before_hou");
					}else if (tim >= 60){
						ite.interval = l("connect_time") + String(parseInt(tim/60))+l("before_min");
					}else{
						ite.interval = l("connect_time") + l("just_now");
					}
					staShowList.push(ite);
				}
			}
			showSelList();
		});
	}

	/* 格式化数据 */
	function addStaList(arr){

		if (arr === null || arr instanceof Array === false){
			return;
		}
		for (var i = 0; i < arr.length; i++){
			for (var key in arr[i]){
				var ite = {'name':'', 'mac':'', 'ip':'', 'other':'', 'is_host':false};
                ite.name = decodeURIComponent(arr[i][key].name);
                ite.name = (ite.name === '' || ite.name === '-') ? l('non_name') : ite.name;
				ite.mac = arr[i][key].mac.toUpperCase();
				ite.ip = (arr[i][key].ip === '') ? '' : ' | ' + arr[i][key].ip;

				/* 要过滤掉已在白名单的设备 */
				if (isInWl(ite.mac) === true && ite.mac !== ""){
					continue;
				}
				/* 本机 */
				if (ite.mac === curHostMac){
					itemCurHost.name = ite.name;
					itemCurHost.mac = ite.mac;
					itemCurHost.ip = ite.ip;
					itemCurHost.other = l('is_host_text');
					itemCurHost.is_host = true;
					continue;
				}
				staShowList.push(ite);
			}
		}
	}

	/* 显示选择站点的列表数据 */
	function showSelList(){

		$('#sta_list_field').empty();/* 先清空 */
		if (itemCurHost.mac !== "" && curHostMac !== EMPTY_MAC_STR){
			staShowList.unshift(itemCurHost); /* 把当前主机放在第一位 */
			itemCurHost = {'name':'', 'mac':'', 'ip':'','other':'', 'is_host':false}; /* init */
		}

		for (var i = 0; i < staShowList.length; i++){
			$('#sta_list_field').render('sta_list_field_template', staShowList[i]).trigger('create');
		}

		$('span.prompt-info')[0].innerHTML = gEnable === true ? l("blocked_sta_tip"):l("connected_sta_tip");
		$.mobile.changePage('#sta_page');
	}

	/* 循环加入白名单 */
	function addWlbyIter(){

		if (addSelIndex < selectedList.length && addSelIndex < MAX_WHITELIST_NUM){
			var hostNameStr = "";
			if (selectedList[addSelIndex].mac == ""){
				addSelIndex++;
				addWlbyIter();
				return;
			}

			if (selectedList[addSelIndex].name != ""){
				hostNameStr = encodeURIComponent(selectedList[addSelIndex].name);
			}
			var reqData = {'method':'add', 'wlan_access':{'table':'white_list', 'name': getNewWlKey(),
				  'para':{'name': hostNameStr, 'mac': selectedList[addSelIndex].mac}}};

			callAjax(reqData, function(res){
				if (res.error_code !== 0){
					dismissLoading();
					dialog({'content' : l('error' + res.error_code), 'close' : true});
					return;
				}

				addSelIndex++;
				addWlbyIter();
			});
		} else {
			setSwitcher(refreshWhiteList);
			return;
		}
	}
	/* 确认提交选择条目. */
	function clickSelConfirm(){
		selectedList.length = 0; /* 清空已选择列表. */
		$('input[name="sta_list_checkbox"]:checked').each(function(){
			var macStr = $(this).val().toUpperCase();
			var nameStr = $('#' + $(this).attr('id') + '_name').text();
			selectedList.push({'name': nameStr, 'mac': macStr});
		});

		if (selectedList.length + whitelist.length > MAX_WHITELIST_NUM){
			var tip = l('upper_limit_prefix') + MAX_WHITELIST_NUM + l('upper_limit_suffix');
			dialog({'content': tip,'close': true});
			return;
		}

		if (0 == selectedList.length){
			if (gEnable){
				$.mobile.changePage("#main_page");/* 功能已经打开，直接返回 */
				return;
			}

			if (0 === whitelist.length){
				/* 如果白名单为空，则提醒用户所有设备将无法连接至主人网络 */
				dialog({'content': l('white_list_empty_warn'), 'buttongroup' : {'left': l('cancel'), 'right' : l('confirm')}}, function(curResult) {
					if (curResult){
						loading(l('saving'));
						setSwitcher(refreshWhiteList);
					}
				});
			} else {
				loading(l('saving'));
				setSwitcher(refreshWhiteList);
			}
		} else {
			addSelIndex = 0;
			loading(l('saving'));
			addWlbyIter();/* 循环添加 */
		}
	}

	/* 设置使能开关 */
	function setSwitcher(callback) {

		var stu = (($("#wac_switch").val() === "on") ? SWITCH_ON : SWITCH_OFF);
		var reqData = {};

		if (stu === SWITCH_OFF && gEnable === false){
			return;
		}

		reqData = {'method':'set', 'wlan_access':{'config':{'enable': stu}}};
		callAjax(reqData, function(res){
			dismissLoading();
			if (res.error_code !== 0) {
				dialog({content: l('error' + res.error_code), close: true});
				return;
			} else {
				gEnable = stu === SWITCH_ON;
			}

			typeof callback === "function" && callback();
		});
	}

	/* 查询设备的品牌信息 */
	function brandSearch(macString){
		var mac = macString.substring(0, 8).toUpperCase();
		var re = /:/g;
		var macStr;
		var brand = "";

		mac = mac.replace(/:/g, "-");
		for (var key in MacBrands){
			if (undefined != (macStr = MacBrands[key])){
				if (macStr.indexOf(mac) >= 0){
					brand = key;
					break;
				}
			}
		}

		if (brand != ""){
			switch(brand){
			case "Apple": return l('Apple');
			case "Samsung": return l('Samsung');
			case "OPPO": return l('OPPO');
			case "LG": return l('LG');
			case "Lenovo": return l('Lenovo');
			case "HuaWei": return l('HuaWei');
			case "ZTE": return l('ZTE');
			case "Coolpad": return l('Coolpad');
			case "XiaoMi": return l('XiaoMi');
			case "MeiZu": return l('MeiZu');
			case "Google": return l('Google');
			case "Microsoft": return l('Microsoft');
			case "MOTO": return l('MOTO');
			case "Sony": return l('Sony');
			case "HTC": return l('HTC');
			case "HP": return l('HP');
			case "Dell": return l('Dell');
			case "Acer": return l('Acer');
			case "Toshiba": return l('Toshiba');
			case "ASUS": return l('ASUS');
			default: break;
			}
		}
		return "";
	}
})(jQuery);
