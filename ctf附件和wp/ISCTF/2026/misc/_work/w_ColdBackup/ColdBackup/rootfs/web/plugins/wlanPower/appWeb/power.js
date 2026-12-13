(function($) {
    'use strict';

    //是否有5G频段
    var gWlan_5g = false;
	var numOfPower = 2;

	/* 获取信号级别数 */
	var data = {'method':'get', 'wireless_power':{'name':'power_info'}};
	ready(callAjax(data), getNumPowerCallback);

    $(function() {
        $('#slider_power_third').change(function() {
            highlightThird();
        });

		 $('#slider_power_sec').change(function() {
            highlightSec();
        });

        $('#save').click(function() {
			var value = '';

			if (numOfPower == 2) {
				value = $('#slider_power_sec').val();
				switch (value) {
					case '0':
						setPower('1');
						break;
					case '100':
						setPower('0');
						break;
				}
			} else if (numOfPower == 3) {
				value = $('#slider_power_third').val();
				switch (value) {
					case '0':
						setPower('2');
						break;
					case '50':
						setPower('1');
						break;
					case '100':
						setPower('0');
						break;
				}
			}
        });

        $('.ui-grid-b .ui-block-a').click(function() {
            $('#slider_power_third').val(0).slider('refresh');
            highlightThird();
        });

        $('.ui-grid-b .ui-block-b').click(function() {
            $('#slider_power_third').val(50).slider('refresh');
            highlightThird();
        });

        $('.ui-grid-b .ui-block-c').click(function() {
            $('#slider_power_third').val(100).slider('refresh');
            highlightThird();
        });

		$('.ui-grid-a .ui-block-a').click(function() {
            $('#slider_power_sec').val(0).slider('refresh');
            highlightSec();
        });

        $('.ui-grid-a .ui-block-b').click(function() {
            $('#slider_power_sec').val(100).slider('refresh');
            highlightSec();
        });
    });

	function getNumPowerCallback(result) {
		if (0 == result.error_code) {
			if (result.wireless_power.power_info.power_list.length == 2) {
				numOfPower = 2;
				$('#sec_power').removeClass('hidden');
				$('#third_power').addClass('hidden');
			} else if (result.wireless_power.power_info.power_list.length == 3) {
				numOfPower = 3;
				$('#third_power').removeClass('hidden');
				$('#sec_power').addClass('hidden');
			}

			data = {'method':'get', 'wireless':{'name':'wlan_host_2g'}, 'function':{'name':'module_spec'}};

			callAjax(data, getCurPowerCallback);
		} else {
			 dialog({'content':l('error' + result.error_code), 'close':true}, null);
            return;
		}
	}

    function getCurPowerCallback(result) {
        if (result.error_code !== 0) {
            dialog({'content':l('error' + result.error_code), 'close':true}, null);
            return;
        }

        var power = result.wireless.wlan_host_2g.power;
        var value = '0';

		if (numOfPower == 3) {
			switch (power) {
				case '0':
					value = '100';
					break;
				case '1':
					value = '50';
					break;
				case '2':
					value = '0';
					break;
			}
			$('#slider_power_third').val(value);
			$('#slider_power_third').slider('refresh');
			highlightThird();
		} else if (numOfPower == 2) {
			switch (power) {
				case '0':
					value = '100';
					break;
				case '1':
					value = '0';
					break;
			}
			$('#slider_power_sec').val(value);
			$('#slider_power_sec').slider('refresh');
			highlightSec()
		}

        //检查5G频段
        if (result.function.module_spec.module_list.hasOwnProperty('wlan_5g') === true) {
            gWlan_5g = true;
        }
        else {
            gWlan_5g = false;
        }
    }

    function setPower(power) {
        var data = {'method':'set', 'wireless':{'wlan_host_2g':{'power':power}}};
        if (gWlan_5g === true) {
            data.wireless.wlan_host_5g = {'power':power};
        }

        callAjax(data, setPowerCallback);
    }

    function setPowerCallback(result) {
        if (result.error_code !== 0) {
            dialog({'content':l('error' + result.error_code), 'close':true}, null);
            return;
        }

        quit();
    }

    function highlightThird() {
        $('.ui-grid-b label').removeClass('ui-text-hl');

        var value = $('#slider_power_third').val();
        switch (value) {
            case '0':
                $('.ui-grid-b .ui-block-a label').addClass('ui-text-hl');
                break;
            case '50':
                $('.ui-grid-b .ui-block-b label').addClass('ui-text-hl');
                break;
            case '100':
                $('.ui-grid-b .ui-block-c label').addClass('ui-text-hl');
                break;
        }
    }

	function highlightSec() {
        $('.ui-grid-a label').removeClass('ui-text-hl');

        var value = $('#slider_power_sec').val();
        switch (value) {
            case '0':
                $('.ui-grid-a .ui-block-a label').addClass('ui-text-hl');
                break;
            case '100':
                $('.ui-grid-a .ui-block-b label').addClass('ui-text-hl');
                break;
        }
    }
})(jQuery);
