(function($) {
    'use strict';

    var support_5g = false;

    ready(callAjax({
        method: 'get',
        wireless: {
            name: 'wlan_host_2g'
        },
        'function': {
            name: 'module_spec'
        }
    }), function(ret) {
        if (ret.error_code !== 0) {
            dialog({
                content: l('error' + ret.error_code),
                close: true
            });
            return;
        }

        // init
        $('#isolate').val(ret.wireless.wlan_host_2g.isolate).slider('refresh');

        // check if 5g is supported
        if (ret.function.module_spec.wireless5g_mode) {
            support_5g = true;
        }

        // bind handler
        $('#save').on('click', function() {
            var isolate = $('#isolate').val(),
                data = {
                    method: 'set',
                    wireless: {
                        wlan_host_2g: {
                            isolate: isolate
                        }
                    }
                };

            // 5g supported, set isolate as 2.4g's
            if (support_5g) {
                data.wireless.wlan_host_5g = {
                    isolate: isolate
                };
            }

            callAjax(data, function(ret) {
                if (ret.error_code !== 0) {
                    dialog({
                        content: l('error' + ret.error_code),
                        close: true
                    });
                } else {
                  quit();
                }
            });
        });
    });

})(jQuery);
