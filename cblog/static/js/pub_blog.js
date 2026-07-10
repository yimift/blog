console.log('[pub_blog] 脚本已加载');

$(function () {
    console.log('[pub_blog] DOM 就绪，开始初始化');
    let editor = null;
    let isChatOpen = false;

    $(document).on('click', '#ai-toggle-btn', function () {
        const sidebar = $('#ai-sidebar');
//        const mainContent = $('#main-content');
        isChatOpen = !isChatOpen;
        sidebar.toggleClass('open', isChatOpen);
//        if (isChatOpen) {
//            const sidebarWidth = sidebar.width();
//            mainContent.css('margin-right', sidebarWidth + 'px');
//        } else {
//            mainContent.css('margin-right', '0');
//        }
    });

    let isResizing = false;
    let startX = 0;
    let startWidth = 0;

    $('#ai-resizer').mousedown(function (e) {
        isResizing = true;
        startX = e.clientX;
        startWidth = $('#ai-sidebar').width();
        $('#ai-resizer').addClass('active');
        e.preventDefault();
    });

    $(document).mousemove(function (e) {
        if (!isResizing) return;

        const deltaX = startX - e.clientX;
        let newWidth = startWidth + deltaX;

        if (newWidth < 200) newWidth = 200;
        if (newWidth > 600) newWidth = 600;

        $('#ai-sidebar').width(newWidth);
//        $('#main-content').css('margin-right', newWidth + 'px');
    });

    $(document).mouseup(function () {
        if (isResizing) {
            isResizing = false;
            $('#ai-resizer').removeClass('active');
        }
    });

    $(document).on('click', '#ai-clear-btn', function () {
        if (confirm('确定要清空对话记录吗？')) {
            $.ajax({
                url: '/blog/ai/clear',
                method: 'POST',
                headers: {'X-CSRFToken': $('input[name="csrfmiddlewaretoken"]').val()},
                success: function () {
                    $('#ai-messages').html(`
                        <div class="ai-message assistant">
                            <div class="message-content">你好！我是你的AI写作助手。有什么需要帮助的吗？</div>
                        </div>
                    `);
                }
            });
        }
    });

    $(document).on('click', '.ai-quick-command', function () {
        const command = $(this).data('command');
        $('#ai-input').val(command);
        sendChatMessage(command);
    });

    $(document).on('click', '#ai-send-btn', function () {
        const message = $('#ai-input').val().trim();
        if (message) {
            sendChatMessage(message);
        }
    });

    $('#ai-input').keypress(function (e) {
        if (e.which === 13 && !e.shiftKey) {
            e.preventDefault();
            const message = $(this).val().trim();
            if (message) {
                sendChatMessage(message);
            }
        }
    });

    $(document).on('click', '#ai-insert-btn', function () {
        const messages = $('.ai-message.assistant');
        if (messages.length === 0) {
            alert('还没有AI回复内容可以插入');
            return;
        }
        const lastMessage = messages.last().find('.message-content').html();
        if (editor) {
            editor.insertHtml(lastMessage);
            alert('内容已插入编辑器');
        } else {
            alert('编辑器未就绪');
        }
    });

    function sendChatMessage(message) {
        const messagesContainer = $('#ai-messages');
        const csrfToken = $('input[name="csrfmiddlewaretoken"]').val();

        messagesContainer.append(`
            <div class="ai-message user">
                <div class="message-content">${escapeHtml(message)}</div>
            </div>
        `);

        $('#ai-input').val('');
        $('#ai-send-btn').prop('disabled', true);

        messagesContainer.append(`
            <div class="ai-message assistant" id="ai-loading-message">
                <div class="message-content">
                    <div class="ai-loading">
                        <div class="ai-spinner"></div>
                        正在思考中...
                    </div>
                </div>
            </div>
        `);

        messagesContainer.scrollTop(messagesContainer[0].scrollHeight);

        $.ajax({
            url: '/blog/ai/chat',
            method: 'POST',
            contentType: 'application/json',
            dataType: 'json',
            timeout: 120000,
            headers: {'X-CSRFToken': csrfToken},
            data: JSON.stringify({message: message}),
            success: function (result) {
                $('#ai-loading-message').remove();
                if (result.code === 200) {
                    messagesContainer.append(`
                        <div class="ai-message assistant">
                            <div class="message-content">${result.data.reply}</div>
                            <div class="ai-copy-btn" onclick="copyToClipboard(this)">复制内容</div>
                        </div>
                    `);
                } else {
                    messagesContainer.append(`
                        <div class="ai-message assistant">
                            <div class="message-content" style="color: #dc3545;">❌ ${result.message}</div>
                        </div>
                    `);
                }
            },
            error: function (xhr, status) {
                $('#ai-loading-message').remove();
                messagesContainer.append(`
                    <div class="ai-message assistant">
                        <div class="message-content" style="color: #dc3545;">❌ 请求失败，请稍后重试</div>
                    </div>
                `);
            },
            complete: function () {
                $('#ai-send-btn').prop('disabled', false);
                messagesContainer.scrollTop(messagesContainer[0].scrollHeight);
            }
        });
    }

    function escapeHtml(text) {
        const map = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#039;'
        };
        return text.replace(/[&<>"']/g, function(m) { return map[m]; });
    }

    window.copyToClipboard = function(element) {
        const content = $(element).prev('.message-content').text();
        navigator.clipboard.writeText(content).then(function() {
            const originalText = element.textContent;
            element.textContent = '已复制！';
            setTimeout(function() {
                element.textContent = originalText;
            }, 2000);
        }).catch(function() {
            alert('复制失败，请手动复制');
        });
    };

    $(document).on('click', '#ai-generate-btn', function () {
        console.log('[pub_blog] AI 按钮被点击');

        let title = $("input[name='title']").val().trim();
        if (!title) {
            alert("请先填写标题");
            return;
        }
        if (!editor) {
            alert("编辑器未就绪，请稍候或刷新页面");
            return;
        }

        let keywords = $("#ai-keywords").val().trim();
        let csrfToken = $("input[name='csrfmiddlewaretoken']").val();

        $("#ai-generate-btn").prop("disabled", true);
        $("#ai-loading").show();

        $.ajax({
            url: '/blog/ai/generate',
            method: 'POST',
            contentType: 'application/json',
            dataType: 'json',
            timeout: 120000,
            headers: {'X-CSRFToken': csrfToken},
            data: JSON.stringify({title: title, keywords: keywords}),
            success: function (result) {
                console.log('[pub_blog] AI 返回:', result);
                if (result.code == 200) {
                    editor.setHtml(result.data.content);
                } else {
                    alert(result.message || '生成失败');
                }
            },
            error: function (xhr, status) {
                console.error('[pub_blog] AI 请求失败:', status, xhr.status, xhr.responseText);
                if (status === 'timeout') {
                    alert('请求超时，AI 生成较慢，请稍后重试');
                } else if (xhr.status === 403) {
                    alert('CSRF 验证失败，请刷新页面后重试');
                } else {
                    alert('请求失败（状态码 ' + xhr.status + '）');
                }
            },
            complete: function () {
                $("#ai-generate-btn").prop("disabled", false);
                $("#ai-loading").hide();
            }
        });
    });

    $(document).on('click', '#submit-btn', function (event) {
        event.preventDefault();

        if (!editor) {
            alert("编辑器未就绪，请刷新页面");
            return;
        }

        let content = editor.getHtml();
        $("<textarea>").attr({
            name: "content",
            style: "display:none"
        }).val(content).appendTo("form");

        $("form").submit();
    });

    try {
        const {createEditor, createToolbar} = window.wangEditor;

        editor = createEditor({
            selector: '#editor-container',
            html: '<p><br></p>',
            config: {
                placeholder: 'Type here...',
                MENU_CONF: {
                    uploadImage: {
                        server: '/blog/upload/image',
                        fieldName: 'file',
                        headers: {
                            'X-CSRFToken': $('input[name="csrfmiddlewaretoken"]').val(),
                        },
                        maxFileSize: 5 * 1024 * 1024,
                        allowedFileTypes: ['image/*'],
                    },
                },
            },
            mode: 'default',
        });

        createToolbar({
            editor,
            selector: '#toolbar-container',
            config: {
                excludeKeys: [],
            },
            mode: 'default',
        });

        console.log('[pub_blog] 编辑器初始化成功');
    } catch (e) {
        console.error('[pub_blog] 编辑器初始化失败:', e);
        alert('编辑器加载失败：' + e.message);
    }
});
