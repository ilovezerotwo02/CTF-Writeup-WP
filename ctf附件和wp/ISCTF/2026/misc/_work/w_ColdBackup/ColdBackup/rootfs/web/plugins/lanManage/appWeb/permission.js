(function($) {
    'use strict';

    var macs = [],
        current_mac = '',
        MAX_HOST_LEN = 4;

    ready(callAjax({
        method: 'get',
        firewall: {
            name: 'lan_manage'
        },
        network: {
            name: 'iface_mac'
        }
    }), function(ret) {
        if (ret.error_code !== 0) {
            dialog({
                content: l('error' + ret.error_code),
                close: true
            });
            return;
        }

        // update global
        current_mac = ret.network.iface_mac.host;

        ret.firewall.lan_manage.enable_all === '0' && $('#manage_method').text(l('only_specified'));
        tables('mac', ret.firewall.lan_manage, function(k, item) {
            (is_mac(item) === true) && macs.push({mac: item});
        });
        $('#chosen_method').render('specified_devices', {macs: macs}).listview().listview('refresh');

        if (ret.firewall.lan_manage.enable_all === '0') {
            // only specified devices can access
            $('#only_specified').attr('checked', true).trigger('refresh');
            $('#chosen_method').children(':not(:first-child):not(:nth-child(2))').show();
        } else {
            // all devices can access
            $('#lan_access').attr('checked', true).trigger('refresh');
            $('#chosen_method').children(':not(:first-child):not(:nth-child(2))').hide();
        }

        bindHandlers();
    });

    function bindHandlers() {
        // save the hole config
        $('#method_save').on('click', function() {
            var lan_manage = {
                    enable_all: Number($('[name="method"]:checked')[0].id === 'lan_access').toString(),
                };

            if (lan_manage.enable_all === '0') {
                var index = 0,
                    hasCurrent = false;

                $('.already').each(function(i) {
                    var mac = $(this).fetchText();

                    index = i + 1;

                    lan_manage['mac' + index] = mac;
                    if (isMacEqual(mac, current_mac)) {
                        hasCurrent = true;
                    }
                });

                if (!lan_manage.mac1) {
                    // no mac at all, refuse to save
                    dialog({
                        content: l('no_mac_error'),
                        close: true
                    });
                    return;
                } else {
                    // fullfill to 4 mac
                    for (index++; index <= 4; index++) {
                        lan_manage['mac' + index] = '00-00-00-00-00-00';
                    }
                }

                if (!hasCurrent) {
                    // no current mac, alert
                    dialog({
                        content: l('no_current_mac'),
                        buttongroup: {
                            left: l('no'),
                            right: l('yes')
                        }
                    }, function(answer) {
                        if (answer) {
                            save();
                        }
                    });
                } else {
                    save();
                }
            } else {
                save();
            }

            function save() {
                callAjax({
                    method: 'set',
                    firewall: {
                        lan_manage: lan_manage
                    }
                }).done(function(ret) {
                    if (ret.error_code !== 0) {
                        dialog({
                            content: l('error' + ret.error_code),
                            close: true
                        });
                    } else {
                      quit();
                    }
                });
            }
        });

        // delete a mac address
        $('body').on('click', '.delete-icon', function(e) {
            var $that = $(this),
                text = isMacEqual($that.parent().fetchText(), current_mac) ? l('delete_current_confirm') : l('delete_confirm');

            e.preventDefault();
            $that.parent().removeClass('ui-btn-active');

            dialog({
                content: text,
                buttongroup: {
                    left: l('no'),
                    right: l('yes')
                }
            }, function(answer) {
                if (answer) {
                    $that.parent().parent().remove();
                }
            });
        });

        // change method
        $('#lan_access').on('change', function() {
            $('#manage_method').replaceText(l('lan_access'));
            $('#chosen_method').children(':not(:first-child):not(:nth-child(2))').hide();

            $.mobile.changePage('#dashboard');
        });
        $('#only_specified').on('change', function() {
            $('#manage_method').replaceText(l('only_specified'));
            $('#chosen_method').children(':not(:first-child):not(:nth-child(2))').show();

            $.mobile.changePage('#dashboard');
        });

        // host_info page
        $('body').on('click', '#host_info_button', function(e) {
            if ($('.already').length >= MAX_HOST_LEN) {
                // already reach the max, refuse to continue
                e.preventDefault()
                $(this).removeClass('ui-btn-active');
                dialog({
                    content: l('reach_limit'),
                    close: true
                });
                return;
            }

            // load connected devices from host_info
            callAjax({
                method: 'get',
                hosts_info: {
                    table: 'host_info'
                }
            }).done(function(ret) {
                if (ret.error_code !== 0) {
                    dialog({
                        content: l('error' + ret.error_code),
                        close: true
                    });
                    return;
                }

                var alreadys = [],
                    hosts = [];

                $('.already').each(function() {
                    alreadys.push($(this).text());
                });
                $.each(ret.hosts_info.host_info, function(k, item) {
                    for (var k in item) {
                        item = item[k];
                        break;
                    }

                    item.is_host = isMacEqual(current_mac, item.mac);

                    for (var i = alreadys.length - 1; i >= 0; i--) {
                        if (isMacEqual(item.mac, alreadys[i])) {
                            item.added = true;
                        }
                    }

                    item.hostname = decodeURIComponent(item.hostname) || l('anonymous');

                    if (item.added) {
                        hosts.push(item);
                    } else {
                        hosts.unshift(item);
                    }
                })
                $('#host_info_content').empty().render('host_info_template', {hosts: hosts}).trigger('create');
            });
        });

        // select the mac in host info page
        $('body').on('click', '.ui-checkbox', function(e) {
            var $input = $(this).find('input'),
                val = $input[0].checked;

            // NOTICE: val is not changing in this callback, so the real future state is the opposite
            if (!val && $('.already').length + $('[name="host_info_checkbox"]:checked').length + 1 > MAX_HOST_LEN) {
                dialog({
                    content: l('rechoose'),
                    close: true
                });
            }
        });

        // save the selected mac in host info page
        $('#host_info_save').on('click', function() {
            if ($('.already').length + $('[name="host_info_checkbox"]:checked').length > MAX_HOST_LEN) {
                dialog({
                    content: l('rechoose'),
                    close: true
                });
            } else {
                var macs = [];
                $('[name="host_info_checkbox"]:checked').each(function() {
                    macs.push({mac: $(this).val()});
                });

                var $parent;
                if ($('.already').length) {
                    $parent = $('.already:last').parent();
                } else {
                    $parent = $('#border-no-top');
                }
                render('new_devices', {macs: macs}, function($html) {
                    $parent.after($html);
                });
                $('#chosen_method').listview('refresh');
                $.mobile.changePage('#dashboard');
            }
        });

        // manual input page
        $('body').on('click', '#manual_input_button', function(e) {
            if ($('.already').length >= MAX_HOST_LEN) {
                // already reach the max, refuse to continue
                e.preventDefault();
                $(this).removeClass('ui-btn-active');
                dialog({
                    content: l('reach_limit'),
                    close: true
                });
                return;
            }

            // clear input value, leave one input
            $('#manual_input_group').children(':not(:first-child):not(:nth-child(2))').empty();
            $('#manual_input_group').children(':not(:first-child):not(:nth-child(2))').remove();
            $('#mac_input').val('');
        });

        // add a new manual input
        $('#continue_button').on('click', function(e) {
            var len = $('.already').length + $('.from_input').length;
            if (len < MAX_HOST_LEN) {
                $('#manual_input_group').render('mac_input_template', {id: len+1}).trigger('create');
            } else {
                dialog({
                    content: l('reach_limit'),
                    close: true
                });
            }
        });

        // save tha manual inputs
        $('#manual_save').on('click', function() {
            var macs = [],
                allValid = true;
            $('.from_input').each(function() {
                var val = this.value;
                if (val && is_mac(val) !== true) {
                    allValid = is_mac(val);
                }
                if (val) {
                    macs.push({mac: val});
                }
            });
            if (allValid !== true) {
                dialog({
                    content: l('error' + allValid),
                    close: true
                });
                return;
            }

            if (checkDuplicated(macs)) {
                render('new_devices', {macs: macs}, function($html) {
                    if ($('.already').length) {
                        $('.already:last').parent().after($html);
                    } else {
                        $('#border-no-top').after($html);
                    }
                });
                $('#chosen_method').listview('refresh');
                $.mobile.changePage('#dashboard');
            }
        });

        // edit page
        var modified;
        $('body').on('click', '.already', function() {
            // edit the mac already added in the host_info
            $('#input_for_edit').val($(this).text());
            modified = this.id;
        });

        $('#edit_save').on('click', function() {
            var val = $('#input_for_edit').val();
            if (is_mac(val) !== true) {
                dialog({
                    content: l('error' + is_mac(val)),
                    close: true
                });
            } else if (checkDuplicated([{mac: val}], modified)) {
                // ensure arrow not been removed
                $('#' + modified).replaceText(val);
                $('#' + modified).attr('id', 'already_' + val);
                $.mobile.changePage('#dashboard');
            }
        });
    }

    function checkDuplicated(macs, modified) {
        // check duplicated with the already accepted one
        var $alreadys = $('.already');
        for (var i = $alreadys.length - 1; i >= 0; i--) {
            // edit
            if ($alreadys.eq(i).attr('id') === modified) {
                continue;
            }

            var mac = $alreadys.eq(i).text();
            for (var j = 0, len = macs.length; j < len; j++) {
                if (isMacEqual(mac, macs[j].mac)) {
                    dialog({
                        content: l('mac_duplicate').replace(/(.*){{mac}}(.*)/, '$1' + mac + '$2'),
                        close: true
                    });
                    return false;
                }
            }
        }

        // check duplicated with the input list
        for (i = 0; i < len; i++) {
            for (j = i + 1; j < len; j++) {
                if (isMacEqual(macs[i].mac, macs[j].mac)) {
                    dialog({
                        content: l('mac_duplicate').replace(/(.*){{mac}}(.*)/, '$1' + macs[i].mac + '$2'),
                        close: true
                    });
                    return false;
                }
            }
        }
        return true;
    }

    function isMacEqual(src, dest) {
      src = src.toLowerCase().replace(/:/g, '-');
      dest = dest.toLowerCase().replace(/:/g, '-');

      return src === dest;
    }
})(jQuery);
