(function($) {
    'use strict';

    var COMMON_SERVER = {
            DNS:    {port: '53',   protocal: 'all'},
            FTP:    {port: '21',   protocal: 'tcp'},
            Gopher: {port: '70',   protocal: 'tcp'},
            HTTP:   {port: '80',   protocal: 'tcp'},
            NNTP:   {port: '119',  protocal: 'tcp'},
            POP3:   {port: '110',  protocal: 'tcp'},
            PPTP:   {port: '1723', protocal: 'all'},
            SMTP:   {port: '25',   protocal: 'tcp'},
            SOCK:   {port: '1080', protocal: 'all'},
            Telnet: {port: '23',   protocal: 'tcp'},
        },
        modified,
        redirects = [];

    ready(callAjax({
        method: 'get',
        firewall: {
            table: 'redirect'
        }
    }), function(ret) {
        initDashboard(ret);
        bindHanlder();

        bindRules({
            external_port: [
                [is_ports, l('port_error')],
                [function(val) {
                    var start, end;
                    if (/(\d*)-(\d*)/.test(val)) {
                        start = Number(RegExp.$1);
                        end = Number(RegExp.$2);
                        if (start > end) {
                            start = Number(RegExp.$2);
                            end = Number(RegExp.$1);
                        }
                    } else {
                        start = end = val;
                    }

                    var $ports = $('[data-port]'),
                        ports, s, e;
                    for (var i = $ports.length - 1; i >= 0; i--) {
                        // edit, so ports should be equal
                        if (!is_add && modified === $ports[i].id) {
                            continue;
                        }

                        ports = $ports.eq(i).attr('data-port');
                        if (/(\d*)-(\d*)/.test(ports)) {
                            s = RegExp.$1;
                            e = RegExp.$2;
                            if (is_between(start, s, e) || is_between(end, s, e)) {
                                return false;
                            }
                        } else {
                            if (is_between(ports, start, end)) {
                                return false;
                            }
                        }
                    }
                    return true;
                }, l('port_duplicated')]
            ],
            internal_port: [
                [function(val) {
                    return !val || val === '0' || is_ports(val);
                }, l('port_error')],
                [function(val) {
                    if (/(\d*)-(\d*)/.test(val)) {
                        var start = RegExp.$1,
                            end = RegExp.$2;

                        /(\d*)-(\d*)/.test($('#external_port').val());
                        var s = RegExp.$1,
                            e = RegExp.$2;

                        return (start === s && end === e) || (start === e && end === s);
                    } else {
                        return true;
                    }
                }, l('port_over_range')]
            ]
        });
    });

    function initDashboard(ret) {
        if (ret.error_code !== 0) {
            dialog({
                content: l('error' + ret.error_code),
                close: true
            });
            return;
        }

        redirects = [];
        $.each(ret.firewall.redirect, function(i, item) {
            var server = l('other');

            for (var redirect in item) {
                item = item[redirect];
                break;
            }
            for (var k in COMMON_SERVER) {
                if (COMMON_SERVER[k].port === item.src_dport_start && COMMON_SERVER[k].protocal === item.proto) {
                    server = k;
                    break;
                }
            }

            redirects.push($.extend(item, {
                index: redirects.length,
                redirect: redirect,
                server: server,
                port: item.src_dport_start === item.src_dport_end ? item.src_dport_start : item.src_dport_start + '-' + item.src_dport_end
            }));
        });

        $('#list_container').children(':not(:first-child)').remove();
        $('#list_container').render('list_template', {redirects: redirects}).listview().listview('refresh');
    }

    // global flag to indicate current process is add or edit
    var is_add = false;
    // reset add_edit page
    function reset(item) {
        item = item || {};

        if (is_add) {
            $('#add_edit_tip').text(l('add_vs'));
        } else {
            $('#add_edit_tip').text(l('edit_vs'));
        }

        $('#ip').val(item.dest_ip);

        // common server
        if ($('[name="common_server"]:checked').length !== 0) {
            $('[name="common_server"]:checked')[0].checked = false;
        }
        var text = l('other'); // set to other first
        $('[name="common_server"][value="other"]')[0].checked = true;
        for (var k in COMMON_SERVER) {
            if (COMMON_SERVER[k].port === item.src_dport_start && COMMON_SERVER[k].protocal === item.proto) {
                text = k;
                $('[name="common_server"][value="other"]')[0].checked = false;
                $('[name="common_server"][value="' + text + '"]')[0].checked = true;
                break;
            }
        }
        $('#common_server_button').replaceText(text);
        $('[name="common_server"]').checkboxradio().checkboxradio('refresh');

        // port
        var external = '';
        if (item.src_dport_start === item.src_dport_end) {
            external = item.src_dport_start;
        } else {
            external = item.src_dport_start + '-' + item.src_dport_end;
        }
        $('#external_port').val(external);
        if (item.dest_port === '0') {
            $('#internal_port').val(external);
        } else {
            $('#internal_port').val(item.dest_port);
        }

        // protocal
        if ($('[name="protocal"]:checked').length !== 0) {
            $('[name="protocal"]:checked')[0].checked = false;
        }
        if (item.proto) {
            text = item.proto.toUpperCase();
            $('[name="protocal"][value="' + item.proto + '"]')[0].checked = true;
        } else {
            text = 'ALL'
            $('[name="protocal"][value="all"]')[0].checked = true;
        }
        $('#protocal_button').replaceText(text);
        $('[name="protocal"]').checkboxradio().checkboxradio('refresh');

        dismissError();
    }

    function bindHanlder() {
        // add
        $('#add_button').on('click', function() {
            is_add = true;
            reset();
        });

        // edit
        $('body').on('click', '.already', function() {
            is_add = false;
            modified = this.id;
            reset(redirects[Number($(this).attr('data-index'))]);
        });

        // delete
        $('body').on('click', '.delete-icon', function(e) {
            e.preventDefault();
            $(this).parent().removeClass('ui-btn-active');

            var that = this;
            dialog({
                content: l('delete_confirm'),
                buttongroup: {
                    left: l('no'),
                    right: l('yes')
                }
            }, function(answer) {
                if (answer) {
                    callAjax({
                        method: 'delete',
                        firewall: {
                            name: [$(that).parent().attr('id')]
                        }
                    }).done(function(ret) {
                        if (ret.error_code !== 0) {
                            dialog({
                                content: l('error' + ret.error_code),
                                close: true
                            });
                            return;
                        }

                        callAjax({
                            method: 'get',
                            firewall: {
                                table: 'redirect'
                            }
                        }).done(function(ret) {
                            initDashboard(ret);
                        });
                    });
                }
            });
        });

        // save
        $('#save').on('click', function() {
            if (is_valid_ip($('#ip').val()) !== true) {
                dialog({
                    content: l('error' + is_valid_ip($('#ip').val())),
                    close: true
                });
                return true;
            } else if (!valid()) {
                return true;
            }

            var external = $('#external_port').val(),
                internal = $('#internal_port').val() || 0,
                start, end;
            if (/(\d*)-(\d*)/.test(external)) {
                start = Number(RegExp.$1);
                end = Number(RegExp.$2);
                if (start > end) {
                    start = Number(RegExp.$2);
                    end = Number(RegExp.$1);
                }
            } else {
                start = end = external;
            }
            if (/-/.test(internal)) {
                internal = 0;
            }

            var data;
            if (is_add) {
                // add redirect

                // find the not used redirect_x
                var name, flag;
                for (var i = 0, len = redirects.length; i <= len; i++) {
                    name = 'redirect_' + i;

                    flag = true;
                    for (var j = redirects.length - 1; j >= 0; j--) {
                        if (redirects[j].redirect === name) {
                            // been used
                            flag = false;
                            break;
                        }
                    }
                    if (flag) {
                        // not been used
                        break;
                    }
                }

                data = {
                    method: 'add',
                    firewall: {
                        table: 'redirect',
                        name: name,
                        para: {
                            dest_ip: $('#ip').val(),
                            dest_port: internal,
                            src_dport_start: start,
                            src_dport_end: end,
                            proto: $('[name="protocal"]:checked').val()
                        }
                    }
                };
            } else {
                // edit redirect

                data = {
                    method: 'set',
                    firewall: {}
                };
                data.firewall[modified] = {
                    dest_ip: $('#ip').val(),
                    dest_port: internal,
                    src_dport_start: start,
                    src_dport_end: end,
                    proto: $('[name="protocal"]:checked').val()
                };
            }

            // send request
            callAjax(data).done(function(ret) {
                if (ret.error_code !== 0) {
                    dialog({
                        content: l('error' + ret.error_code),
                        close: true
                    });
                    return;
                }

                callAjax({
                    method: 'get',
                    firewall: {
                        table: 'redirect'
                    }
                }).done(function(ret) {
                    $.mobile.changePage('');

                    initDashboard(ret);
                });
            });
        });

        $('[name="common_server"]').on('click', function() {
            $.mobile.changePage('#add_edit');

            var checked = $('[name="common_server"]:checked').val();
            if (checked) {
                $('#common_server_button').replaceText(checked === 'other' ? l('other') : checked);
                $('#external_port').val(COMMON_SERVER[checked].port);

                if ($('[name="protocal"]:checked').length) {
                    $('[name="protocal"]:checked')[0].checked = false;
                }
                var protocal = COMMON_SERVER[checked].protocal;
                $('[name="protocal"][value="' + protocal + '"]')[0].checked = true;
                $('[name="protocal"]').checkboxradio().checkboxradio('refresh');

                $('#protocal_button').replaceText(protocal.toUpperCase());
            }
        });

        $('[name="protocal"]').on('click', function() {
            $.mobile.changePage('#add_edit');

            var checked = $('[name="protocal"]:checked').val();
            if (checked) {
                $('#protocal_button').replaceText(checked.toUpperCase());
            }
        });
    }
})(jQuery);
