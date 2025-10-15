# -*- coding: utf-8 -*
from pyfbsdk import *
from pyfbsdk_additions import *

import re, os, sys
from websocket import create_connection
from websocket import setdefaulttimeout
import json
import unbind
from six.moves import html_parser

"""
Last Updata： 2021.7.13
Desciption:   待测试删除characterFace
"""

class MB_Shot_Assistant:

    # ---HELPER FUNCTIONS---
    class Nonlocals(object):
        def __init__(self, **kwargs):
            self.__dict__.update(kwargs)

    # ---USE FOR ASSET---
    class Asset:
        code = "ASSET00001",
        display_name = "Name",
        name = "AssetName",
        asset_folder = '',
        ab_file_status = '',
        task_status = '',
        episode = '',
        asset_type = 'AssetType',
        description = ''

    def __init__(self):
        self.shot_assets = []    #Type Asset
        self.row_assets = []    #Type Asset
        self.shot_selected_items = []    #Type FBSpread Row
        self.tt_selected_items = []     #Type FBSpread Row
        self.shot_name = ''
        self.TT_projects=[]
        self.AB_projects=[]

        self.asset_folders = []
        self.asset_types = []
        self.asset_names = []

        self.json_data = None
        self.login_check = True

        self.user = ''
        self.password = ''

        self.h = html_parser.HTMLParser()

        self.current_project = 'select project'


    def DeleteObjs(self):
        Sys = FBSystem()
        sel = FBModelList()
        FBGetSelectedModels(sel)
        def SelectBranch(topModel):
            '''
            Selects the given model and all of its descendants. Note that this
            function does not clear the current selection -- that's the caller's
            responsibility, if desired.
            '''
            for childModel in topModel.Children:
                SelectBranch(childModel)

            topModel.Selected = True
        def SelectRootFolder(node):
            if node.Parents:
                for p in node.Parents:
                    if p.ClassName() == 'FBFolder':
                        p.Selected = True
                        SelectRootFolder(p)
        def Delete(sel):
            '''
            Delete All Sel Nodes
            '''
            for s in sel:
                # print "Name:", s.LongName, "Class:", s.ClassName()
                try:
                    # print ("<%s> %s"%(s.ClassName(), s.LongName))
                    _temp = s.LongName

                except (unbind.UnboundWrapperError) as e:
                    if type(e) == unbind.UnboundWrapperError:
                        print ("Error ", s)
                        continue
                try:
                    # print "Delete", s.LongName
                    s.FBDelete()
                except:
                    print ("Name:", s.LongName, "Class:", s.ClassName())
                    print ("Failure")

            sel = []
            return sel

        if not len(sel) > 0:
            mes = "没 有 选 择 物 体"
            # FBMessageBox ("   ", mes, "OK", None, None)
        else:
            sel_root = []
            for each in sel:
                if each.LongName != None:
                    if each.Parent == None:
                        sel_root.append(each)
            all_sel = []
            namespaces = []
            for root in sel_root:
                root_name = root.LongName.split(":")[0]
                if Sys.Scene.NamespaceGet(root_name):
                    if root_name not in namespaces:
                        namespaces.append(root_name)
                
                SelectBranch(root)
                all_nodes = FBModelList()
                FBGetSelectedModels(all_nodes)
                """Select All nodes that match to Root Name"""
                for each in all_nodes:
                    # print '--------------------------------------------'
                    # print "Node: ", each.LongName
                    # print "mat", len(each.Materials)
                    material = each.Materials
                    if material:
                        for mat in material:
                            mat_tex = mat.GetTexture()
                            if mat_tex:
                                mat_tex.Selected = True
                                SelectRootFolder(mat_tex)
                                SelectRootFolder(mat_tex.Video)
                            SelectRootFolder(mat)
                    shade = each.Shaders
                    if shade:
                        for sd in shade:
                            SelectRootFolder(sd)
                            sd.Selected = True
                    texture = each.Textures
                    if texture:
                        for tex in texture:
                            SelectRootFolder(tex)
                            tex.Selected = True

                for char in Sys.Scene.Characters:
                    result = re.search(r"(.*)(_\d+)", root_name)
                    if result:
                        if re.search(result.group(1), char.LongName) and re.search(" " + result.group(2).replace('_',''), char.LongName):
                            char.Selected = True
                            SelectRootFolder(char)
                    else:
                        if root_name == char.Name:
                            char.Selected = True
                            SelectRootFolder(char)
                            
                for face in Sys.Scene.CharacterFaces:
                    result = re.search(r"(.*)(_\d+)", root_name)
                    if result:
                        if re.search(result.group(1), face.LongName) and re.search(" " + result.group(2).replace('_',''), face.LongName):
                            face.Selected = True
                            SelectRootFolder(face)
                    else:
                        if root_name  + "_FaceBS" == face.Name:
                            face.Selected = True
                            SelectRootFolder(face)

                for rig in Sys.Scene.ControlSets:
                    result = re.search(r"(.*)(_\d+)", root_name)
                    if result:
                        if re.search(result.group(1), rig.LongName) and re.search(" " + result.group(2).replace('_',''), rig.LongName):
                            rig.Selected = True
                            SelectRootFolder(rig)
                    else:
                        if root_name + "_Control Rig" == rig.Name:
                            rig.Selected = True
                            SelectRootFolder(rig)

                for Set in Sys.Scene.Sets:
                    result = re.search(r"(.*)(_\d+)", root_name)
                    if result:
                        if re.search(result.group(1), Set.LongName) and re.search(" " + result.group(2).replace('_',''), Set.LongName):
                            Set.Selected = True
                            SelectRootFolder(Set)
                    else:
                        if re.search(root_name, Set.LongName) and not re.search(r" \d+", Set.LongName):
                            Set.Selected = True
                            SelectRootFolder(Set)

                for handle in Sys.Scene.Handles:
                    result = re.search(r"(.*)(_\d+)", root_name)
                    if result:
                        if re.search(result.group(1), handle.LongName) and re.search(" " + result.group(2).replace('_',''), handle.LongName):
                            handle.Selected = True
                            SelectRootFolder(handle)

                    else:
                        if re.search(root_name, handle.LongName) and not re.search(r" \d+", handle.LongName):
                        # if root_name + "_Handle" == handle.Name:
                            handle.Selected = True
                            SelectRootFolder(handle)
                            
                for dev in Sys.Scene.Devices:
                    result = re.search(r"(.*)(_\d+)", root_name)
                    if result:
                        if re.search(result.group(1), dev.LongName) and re.search(" " + result.group(2).replace('_',''), dev.LongName):
                            dev.Selected = True
                            SelectRootFolder(dev)
                    else:
                        if re.search(root_name, dev.LongName) and not re.search(r" \d+", dev.LongName):
                            dev.Selected = True
                            SelectRootFolder(dev)

                for pose in Sys.Scene.Poses:
                    result = re.search(r"(.*)(_\d+)", root_name)
                    if result:
                        if re.search(result.group(1), pose.LongName) and re.search(" " + result.group(2).replace('_',''), pose.LongName):
                            pose.Selected = True
                            SelectRootFolder(pose)
                    else:
                        if re.search(root_name, pose.LongName) and not re.search(r" \d+", pose.LongName):
                            pose.Selected = True
                            SelectRootFolder(pose)

                for objpose in Sys.Scene.ObjectPoses:
                    result = re.search(r"(.*)(_\d+)", root_name)
                    if result:
                        if re.search(result.group(1), objpose.LongName) and re.search(" " + result.group(2).replace('_',''), objpose.LongName):
                            objpose.Selected = True
                            SelectRootFolder(objpose)
                    else:
                        if re.search(root_name, objpose.LongName) and not re.search(r" \d+", objpose.LongName):
                            objpose.Selected = True
                            SelectRootFolder(objpose)

                for deformer in Sys.Scene.Deformers:
                    result = re.search(r"(.*)(_\d+)", root_name)
                    if result:
                        if re.search(result.group(1), deformer.LongName) and re.search(" " + result.group(2).replace('_',''), deformer.LongName):
                            deformer.Selected = True
                            SelectRootFolder(deformer)
                    else:
                        if re.search(root_name, deformer.LongName) and not re.search(r" \d+", deformer.LongName):
                            deformer.Selected = True
                            SelectRootFolder(deformer)

                for cons in Sys.Scene.Constraints:
                    for each in cons.Components:
                        for node in all_nodes:
                            if each.FullName == node.FullName:
                                cons.Selected = True
                                SelectRootFolder(cons)

                # # # for char in Sys.Scene.Groups:
                # # #     if re.search(root_name, char.LongName):
                # # #         char.Selected = True
                
                for folder in Sys.Scene.Folders:
                    if folder.Selected == True:
                        if folder.LongName == "Constraints":
                            folder.Selected = False
                            continue
                        else:
                            for item in folder.Items:
                                item.Selected = True

            """Append Selected Nodes to List Waiting to FBDelete"""
            for each in Sys.Scene.Textures:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        all_sel.append(each)
                        # print "Textures", each.LongName
                    # all_sel.append(each.Name)

            for each in Sys.Scene.Shaders:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        all_sel.append(each)
                        # print "Shaders", each.LongName
                    # all_sel.append(each.Name)

            for each in Sys.Scene.Materials:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        all_sel.append(each)
                        # print "Materials", each.LongName
                    # all_sel.append(each.Name)
            
            for each in Sys.Scene.VideoClips:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        all_sel.append(each)
                        # print "Video", each.LongName
                    # all_sel.append(each.Name)
            
            for each in Sys.Scene.ControlSets:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        all_sel.append(each)
                        # print "ControlSets", each.LongName
                    # all_sel.append(each.Name)

            for each in Sys.Scene.Characters:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        all_sel.append(each)
                        # print "Characters", each.LongName
                    # all_sel.append(each.Name)
        
            for each in Sys.Scene.CharacterFaces:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        all_sel.append(each)
                        # print "ControlSets", each.LongName
                    # all_sel.append(each.Name)

            for each in Sys.Scene.Constraints:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        all_sel.append(each)
                        # print "Constraints", each.LongName
                    # all_sel.append(each.Name)
            
            for each in Sys.Scene.Sets:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        all_sel.append(each)
                        # print "Handles", each.LongName
                        # print "Handles", each.LongName, each.ClassName()
                    # all_sel.append(each.Name)
                    
            for each in Sys.Scene.Handles:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        all_sel.append(each)
                        # print "Handles", each.LongName
                        # print "Handles", each.LongName, each.ClassName()
                    # all_sel.append(each.Name)

            for each in Sys.Scene.Devices:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        all_sel.append(each)
                        # print "Handles", each.LongName
                        # print "Handles", each.LongName, each.ClassName()
                    # all_sel.append(each.Name)

            for each in Sys.Scene.Poses:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        all_sel.append(each)
                        # print "Handles", each.LongName
                        # print "Handles", each.LongName, each.ClassName()
                    # all_sel.append(each.Name)
            
            for each in Sys.Scene.ObjectPoses:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        all_sel.append(each)
                        # print "Handles", each.LongName
                        # print "Handles", each.LongName, each.ClassName()
                    # all_sel.append(each.Name)

            for each in Sys.Scene.Groups:
                result = re.search(r"(.*)(_\d+)", root_name)
                if result and each.Selected:
                    if re.search(result.group(1), each.LongName, re.I) and re.search(result.group(2), each.LongName):
                        if each not in all_sel:
                            all_sel.append(each)
                elif each.Selected == True and re.search(root_name, each.LongName, re.I):
                    if each not in all_sel:
                        all_sel.append(each)

            for each in Sys.Scene.Folders:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        all_sel.append(each)
                        # print "Folders", each.LongName
                        # print "Handles", each.LongName, each.ClassName()
                    # all_sel.append(each.Name)

            for each in Sys.Scene.Components:
                if each.Selected == True:
                    # each.FBDelete()
                    if each not in all_sel:
                        if each.ClassName() == "FBAnimationLayer":
                            continue
                        all_sel.append(each)
                        # print "Components", "<%s> %s" %(each.ClassName(), each.LongName)
                    # all_sel.append(each.Name)
            
            for each in all_nodes:
                if each not in all_sel:
                    # print "exact nodes", "<%s> %s" %(each.ClassName(), each.LongName)
                    all_sel.append(each)
            

            Delete(all_sel)           

            for n in namespaces:
                Sys.Scene.NamespaceDelete(n)

            del all_sel, sel_root, namespaces, sel, all_nodes

    def reload_tt_assets(self, control, event):
        if self.current_project == 'select project':
            mes = "没 有 选 择 项 目"
            FBMessageBox ("   ", mes, "OK", None, None)
            self.loadTTProjects()
            return
        print("Sending 'Get Asset'...")
        dic = {}
        dic['type'] = 'mobu'
        dic['opcode'] = 'get_asset'
        dic['project'] = self.current_project

        try:
            print (str(dic))
            self.ws.send(str(dic))
            # self.ws.send("{'type': 'mobu','opcode': 'get_asset','project': "+ "'%s'"%(self.current_project) + "}")
            print("Sent")
            print("Receiving...")
            result = self.ws.recv()
            print("Received '%s'" % len(result))
            self.json_data = json.loads(result)
        except:
            self.json_data = None
        # print ("json data:", json_data)

        if not self.json_data:
            mes = "无法获取TT信息"
            FBMessageBox ("   ", mes, "OK", None, None)
            return
        
        print ('Json Data:', type(self.json_data))
        self.readJsonData(self.json_data)

        self.reload_tactic_tree()

    def readJsonData(self, json_data):

        for data in json_data:
            for key in data:
                if key == "name":
                    if data[key] not in self.asset_names:
                        self.asset_names.append(data[key])
                elif key == "asset_folder":
                    if data[key] not in self.asset_folders and (data[key] != ''):
                        self.asset_folders.append(data[key])
                elif key == "asset_type":
                    if data[key] not in self.asset_types:
                        self.asset_types.append(data[key])

        # print ("asset_folders:", self.asset_folders)
        # print ("asset_types:", self.asset_types)
        # print ("names:", self.asset_names)

    def read_write_login_file(self, swi):
        login_file = os.path.expanduser('~') + '\\' + 'TTLogin' + '.login'
        if not os.path.exists(login_file):
            # login Code
            dic = {}
            dic['code'] = 'login'
            dic['user'] = ''
            dic['password'] = ''
            with open(login_file, "w") as login:
                json.dump(dic, login)
        
        if swi == 1:
            with open(login_file, 'r') as login:
                result = login.read()
                json_data = json.loads(result)
                for data in json_data:
                    if data == 'user':
                        self.user = json_data[data]
                    elif data == 'password':
                        self.password = json_data[data]
        elif swi == 2:
            # login Code
            dic = {}
            dic['code'] = 'login'
            dic['user'] = self.user
            dic['password'] = self.password
            with open(login_file, 'w') as login:
                json.dump(dic, login)


    def loadTTProjects(self):
        print ("Sending Order to WebSocket")
        # self.ws.send("{'type': 'mobu', 'opcode': 'get_project'}")
        dic = {}
        dic['type'] = 'mobu'
        dic['opcode'] = 'get_project'

        try:
            self.ws.send(str(dic))
            print("Sent")
            print("Receiving...")
            result = self.ws.recv()
            print("Received '%s'" % result)
            json_data = json.loads(result)
        except:
            json_data = None
        # print ("json data:", json_data)

        if not json_data or ('JOB ERROR' in json_data):
            mes = "无法获取Project信息"
            FBMessageBox ("   ", mes, "OK", None, None)
            return

        for data in json_data:
            for key in data:
                if key == 'project':
                    self.TT_projects.append(str(data[key]))
                elif key == 'ab_project':
                    self.AB_projects.append(str(data[key]))

    def get_asset_file(self, asset):
        
        if self.current_project == 'select project':
            mes = "没 有 选 择 项 目"
            FBMessageBox ("   ", mes, "OK", None, None)
            return
        
        ass = self.load_asset_status(asset.name)

        ### Using for check asset file status whether User Need to get lastest file by himself 
        check_ass = self.check_asset_status(ass)
        if not check_ass:
            return
        if check_ass.ab_file_status != "normal":
            mes = '物 体 %s 并 非 是 最 新 版:\n' % (check_ass.name) +\
                  '你 需 要 程 序 GET 最 新 版 本 的 物 体 吗？' 
            box = FBMessageBox( "WARNING MESSAGE", mes, "YES", "NO")
            if box == 2:
                return None
        
        # send asset name
        dic = {}
        dic['type'] = 'mobu'
        dic['opcode'] = 'get_latest_asset'
        dic['project'] = self.current_project
        dic['assets'] = [ass.code]

        
        try:
            self.ws.send(str(dic))
            print("Sent")
            print("Receiving...")
            result = self.ws.recv()
            print("Received '%s'" % result)
            json_data = json.loads(result)
        except:
            json_data = None
        # print ("json data:", json_data)

        if not json_data or ('JOB ERROR' in json_data):
            mes = "无法获取asset信息"
            FBMessageBox ("   ", mes, "OK", None, None)
            return

        path = None
        for data in json_data:
            if data == ass.code:
                path = json_data[data] + '/' + ass.name + '.fbx'

        return path

    def reload_tactic_tree(self):
        # Clear FBTree before add tree nodes
        self.load_TacticTreeField.Clear()
        # Add Nodes by asset type and asset folder
        r = self.load_TacticTreeField.GetRoot()
        for ass_type in self.asset_types:
            n_type = self.load_TacticTreeField.InsertLast(r, str(ass_type))
            n_type.Checked = False
            if ass_type == 'Character':
                for ass_folder in self.asset_folders:
                    self.load_TacticTreeField.InsertLast(n_type, str(ass_folder))
        try:
            self.Tactic_Spread.Clear()
        except:
            pass


    def check_name(self, name):
        """check if name is in shot asset"""
        name_list = []
        for ass in self.shot_assets:
            name_list.append(ass.name)

        if name not in name_list:
            return True

        return False


    def check_asset_in_Scene(self, name):
        Sys = FBSystem()
        """check if name is in current Scene"""
        name_list = []
        for each in Sys.Scene.Groups:
            if re.search("SC_", each.Name):
                name_list.append(each.Name)
            if re.search("_Export", each.Name):
                _name = each.Name.replace("_Export", "")
                name_list.append(_name)
        if name in name_list:
            return True

        return False

    def check_asset_status(self, asset):
        # send asset name
        dic = {}
        dic['type'] = 'mobu'
        dic['opcode'] = 'get_asset_by_code'
        dic['project'] = self.current_project
        dic['assets'] = [asset.code]

        try:
            self.ws.send(str(dic))
            print("Sent")
            print("Receiving...")
            result = self.ws.recv()
            print("Received '%s'" % result)
            json_data = json.loads(result)
        except:
            json_data = None
        print ("json data:", json_data)

        if not json_data or ('JOB ERROR' in json_data):
            mes = "无法获取asset信息"
            FBMessageBox ("   ", mes, "OK", None, None)
            return
        
        _asset = asset
        for data in json_data:
            for key in data:
                _asset = self.Asset()
                # _asset.code = str(data['code'])
                _asset.code = data['code']
                _asset.name = str(data['name'])
                _asset.asset_folder = str(data['asset_folder'])
                _asset.ab_file_status = str(data['ab_file_status'])
                _asset.display_name = self.h.unescape(data['display_name']).encode('utf8')
                _asset.task_status = str(data['task_status'])
                _asset.asset_type = str(data['asset_type'])
                _asset.episode = data['episode'].encode('utf8')
        
        return _asset


    def reload_shot_spread(self):
        self.shot_Spread.Clear()

        self.shot_Spread.ColumnAdd('Status')
        self.shot_Spread.ColumnAdd('DisplayName')
        self.shot_Spread.ColumnAdd('Verison')
        self.shot_Spread.ColumnAdd('Episode')
        self.shot_Spread.ColumnAdd('Description')

        # self.shot_Spread.GetColumn(-1).Width = 150

        for i in range(3):
            c = self.shot_Spread.GetColumn(i)
            c.Width = 101

        """get current scence Assets and Add to List"""
        Sys = FBSystem()
        scene_assets = []
        for each in Sys.Scene.Groups:
            if re.search("_Export", each.Name):
                _name = each.Name.replace("_Export", "")
                if self.check_name(_name):
                    _asset = self.Asset()
                    _asset.name = _name
                    self.shot_assets.append(_asset)
                scene_assets.append(each)
            # elif re.search('SC_', each.Name, re.I):
            #     if self.check_name(each.Name):
            #         _asset = self.Asset()
            #         _asset.name = each.Name
            #         self.shot_assets.append(_asset)
            #     scene_assets.append(each)

        """show list"""
        for i in range(len(self.shot_assets)):
            _status = "(D)"
            for asset in scene_assets:
                temp = asset.Name.replace("_Export", "")
                if self.shot_assets[i].name == temp:
                    if asset.Show == True:
                        _status = "(E)"
            row_name = self.shot_assets[i].name + _status
            # self.shot_Spread.RowAdd(row_name, i)
            """get asset status and update to list view"""
            ###Update list view
            current_asset = self.load_asset_status(self.shot_assets[i].name)
            # print ("row", current_asset[i].name)
            r = self.shot_Spread.RowAdd(row_name, i)
            self.shot_Spread.SetCellValue(i, 0, current_asset.task_status)
            self.shot_Spread.SetCellValue(i, 1, current_asset.display_name)
            self.shot_Spread.SetCellValue(i, 3, current_asset.episode)
            self.shot_Spread.SetCellValue(i, 4, current_asset.description)

        self.tt_selected_items = []

    def load_asset_status(self, name):
        if re.search(r'_\d+', name):
            name = re.sub(r'_\d+', '', name)
        # preset asset
        _asset = self.Asset()
        _asset.code = 'None'
        _asset.name = name
        _asset.asset_folder = 'None'
        # _asset.ab_file_status = str(data['ab_file_status'])
        _asset.task_status = 'None'
        _asset.asset_type = 'None'
        _asset.episode = 'None'

        """load asset by name and Return Status"""
        if self.json_data:
            for data in self.json_data:
                for key in data:
                    if key == 'name':
                        if data[key] == name:
                            _asset = self.Asset()
                            # print ('code', type(data['code']), str(data['code']))
                            _asset.code = str(data['code'])
                            _asset.name = str(data['name'])
                            _asset.asset_folder = str(data['asset_folder'])
                            # _asset.ab_file_status = str(data['ab_file_status'])
                            _asset.display_name = self.h.unescape(data['display_name']).encode('utf8')
                            _asset.description = data['description'].encode('utf8')
                            _asset.task_status = str(data['task_status'])
                            _asset.asset_type = str(data['asset_type'])
                            _asset.episode = data['episode'].encode('utf8')
                            # print ('json asset:', _asset.code, _asset.name)
                            return _asset
                            break

        return _asset

    def reload_tt_spread(self):
        self.Tactic_Spread.Clear()

        self.Tactic_Spread.ColumnAdd('Status')
        self.Tactic_Spread.ColumnAdd('DisplayName')
        self.Tactic_Spread.ColumnAdd('Episode')
        self.Tactic_Spread.ColumnAdd('Description')
        
        self.Tactic_Spread.GetColumn(-1).Width = 143
        for i in range(3):
            c = self.Tactic_Spread.GetColumn(i)
            c.Width = 100

        # get tactic asset folder and list files
        ### self.Tactic_Spread.RowAdd(asset_name, index)
        current_asset = self.row_assets
        for i in range(len(current_asset)):
            # print ("row", current_asset[i].name)
            self.Tactic_Spread.RowAdd(current_asset[i].name, i)
            self.Tactic_Spread.SetCellValue(i, 0, current_asset[i].task_status)
            self.Tactic_Spread.SetCellValue(i, 1, current_asset[i].display_name)
            self.Tactic_Spread.SetCellValue(i, 2, current_asset[i].episode)
            self.Tactic_Spread.SetCellValue(i, 3, current_asset[i].description)
        
    def reload_project_list(self):

        list_origin = "select project"

        formats = self.TT_projects
        formats.insert(0, list_origin)
        for format in formats:
            self.project_list.Items.append(format)

        self.project_list.Selected(formats.index(list_origin), True)

    def update_btm_status(self):

        current_path = FBApplication().FBXFileName
        if current_path:
            sg = current_path.split('\\')

            _episode = sg[-5]
            _part = sg[-4]
            _shot = sg[-3]
            self.shot_name = sg[-1].replace('.fbx', '')
        else:
            _episode = '()'
            _part = '()'
            _shot = '()'

        _mes = 'Status: Current Shot Found In TT  ' +\
               _episode + ' > ' +\
               _part + ' > ' +\
               _shot

        self.btm_status_label.Caption = _mes

    def update_asset(self, asset, row):
        if asset.code == None or self.current_project == 'select project':
            self.shot_Spread.SetCellValue(row.Row, 0, asset.task_status)
            self.shot_Spread.SetCellValue(row.Row, 2, asset.ab_file_status)
            return
        # send asset name
        dic = {}
        dic['type'] = 'mobu'
        dic['opcode'] = 'get_asset_by_code'
        dic['project'] = self.current_project
        dic['assets'] = [asset.code]

        try:
            self.ws.send(str(dic))
            print("Sent")
            print("Receiving...")
            result = self.ws.recv()
            print("Received '%s'" % result)
            json_data = json.loads(result)
        except:
            json_data = None
        # print ("json data:", json_data)

        if not json_data or ('JOB ERROR' in json_data):
            mes = "无法获取asset信息"
            FBMessageBox ("   ", mes, "OK", None, None)
            return

        _asset = asset
        for data in json_data:
            for key in data:
                _asset = self.Asset()
                _asset.code = str(data['code'])
                _asset.name = str(data['name'])
                _asset.asset_folder = str(data['asset_folder'])
                _asset.ab_file_status = str(data['ab_file_status'])
                _asset.display_name = self.h.unescape(data['display_name']).encode('utf8')
                _asset.task_status = str(data['task_status'])
                _asset.asset_type = str(data['asset_type'])
                _asset.episode = data['episode'].encode('utf8')

        self.shot_Spread.SetCellValue(row.Row, 0, _asset.task_status)
        self.shot_Spread.SetCellValue(row.Row, 1, _asset.display_name)
        self.shot_Spread.SetCellValue(row.Row, 2, _asset.ab_file_status)
        self.shot_Spread.SetCellValue(row.Row, 3, _asset.episode)

    def count_index(self, name):
        """Check Name List to figure out whethere there are """
        name_list = []
        Sys = FBSystem()
        # get Scene asset and add to the list
        for each in Sys.Scene.Groups:
            if re.search("_Export", each.Name):
                _name = each.Name.replace("_Export", "")
                if re.search(name, _name):
                    name_list.append(_name)
            # elif re.search('SC_', each.Name):
            #     if re.search(name, each.Name):
            #         name_list.append(each.Name)

        # get shot asset in Spread Row and add to the list
        for i in range(len(self.shot_assets)):
            _name = self.shot_Spread.GetRow(i).Caption
            if _name != None:
                _name = re.sub(r'\(\D\)', '', _name)
                # print name, _name
                if re.search(name, _name):
                    # if shot asset and scene asset have same asset in list
                    if _name not in name_list:
                        name_list.append(_name)

        # Count index
        temp = 1
        if len(name_list) == 1:
            return name + "_1"
        for n in name_list:
            sg = re.search(r'_\d+', n)
            if sg:
                index = int(sg.group().replace('_', ''))
                if temp <= index:
                    temp = index + 1
        if temp > 1:
            return name + "_" + str(temp)

        return name

    def set_FbxOption_settings(self, options):
        # options = FBFbxOptions()

        options.SetAll(FBElementAction.kFBElementActionMerge, True)

        options.Actors = FBElementAction.kFBElementActionDiscard
        options.ActorFaces = FBElementAction.kFBElementActionDiscard
        options.ActorFacesAnimation = False
        options.Audio = FBElementAction.kFBElementActionDiscard
        options.Cameras = FBElementAction.kFBElementActionDiscard
        options.CamerasAnimation = False
        options.CharacterExtensions = FBElementAction.kFBElementActionDiscard
        options.Constraints = FBElementAction.kFBElementActionAppend
        options.FileReferences = FBElementAction.kFBElementActionDiscard
        options.KeyingGroups = FBElementAction.kFBElementActionDiscard
        options.Lights = FBElementAction.kFBElementActionDiscard
        options.LightsAnimation = False
        options.Notes = FBElementAction.kFBElementActionDiscard
        options.NotesAnimation = False
        options.OpticalData = FBElementAction.kFBElementActionDiscard
        options.PhysicalProperties = FBElementAction.kFBElementActionDiscard
        options.PhysicalPropertiesAnimation = False
        options.Scripts = FBElementAction.kFBElementActionDiscard
        options.Sets = FBElementAction.kFBElementActionDiscard
        options.Solvers = FBElementAction.kFBElementActionDiscard
        options.SolversAnimation = False
        options.Story = FBElementAction.kFBElementActionDiscard
        options.StoryAnimation = False
        

        options.BaseCameras = False
        options.CameraSwitcherSettings = False
        options.CurrentCameraSettings = False
        options.GlobalLightingSettings = False
        options.TransportSettings = False

        for index in range(options.GetTakeCount()):
            options.SetTakeSelect(index, False)

        options.ShowOptionsDialog = True


    '''******************#
    # Callback Functions #
    #******************'''
    def TreeSelectCallback(self, control, event):
        print ("Node : ",event.TreeNode.Name, " selected.")
        """Set up Asset to Update Row List"""
        self.row_assets = []
        for data in self.json_data:
            for key in data:
                if key == 'asset_folder' or key == 'asset_type':
                    if data[key] == event.TreeNode.Name:
                        _asset = self.Asset()
                        _asset.code = str(data['code'])
                        _asset.name = str(data['name'])
                        _asset.asset_folder = str(data['asset_folder'])
                        _asset.display_name = self.h.unescape(data['display_name']).encode('utf8')
                        _asset.task_status = str(data['task_status'])
                        _asset.asset_type = str(data['asset_type'])
                        _asset.description = data['description'].encode('utf8')
                        _asset.episode = data['episode'].encode('utf8')

                        self.row_assets.append(_asset)

        self.reload_tt_spread()

    def TreeCheckCallback(self, control, event):
        print ("Node : ",event.TreeNode.Name, " checked.")

    def search_btn_callback(self, control, event):
        """search asset from server"""
        search_name = self.Search_word.Text

        try:
            decode = search_name.decode('ascii')
            """get filed text"""
            # search_asset = None
            self.row_assets = []
            for data in self.json_data:
                for key in data:
                    if key == 'name':
                        if re.search(search_name, data[key], re.I):
                            search_asset = self.Asset()
                            search_asset.name = str(data['name'])
                            search_asset.asset_folder = str(data['asset_folder'])
                            search_asset.display_name = self.h.unescape(data['display_name']).encode('utf8')
                            search_asset.task_status = str(data['task_status'])
                            search_asset.description = data['description'].encode('utf8')
                            search_asset.asset_type = str(data['asset_type'])
                            search_asset.episode = data['episode'].encode('utf8')

                            self.row_assets.append(search_asset)
            # else:
            #     for data in self.json_data:
            #         for key in data:
            #             if key == 'asset_folder' or key == 'asset_type':
            #                 if data[key] == self.load_TacticTreeField.SelectedNodes[0].Name:
            #                     _asset = self.Asset()
            #                     _asset.code = str(data['code'])
            #                     _asset.name = str(data['name'])
            #                     _asset.asset_folder = str(data['asset_folder'])
            #                     # _asset.ab_file_status = str(data['ab_file_status'])
            #                     _asset.task_status = str(data['task_status'])
            #                     _asset.asset_type = str(data['asset_type'])
            #                     self.row_assets.append(_asset)

            self.reload_tt_spread()
        except:
            self.row_assets = []
            for data in self.json_data:
                for key in data:
                    if key == 'display_name':
                        _name = self.h.unescape(data['display_name']).encode('utf8')
                        if re.search(search_name, _name):
                            search_asset = self.Asset()
                            search_asset.name = str(data['name'])
                            search_asset.asset_folder = str(data['asset_folder'])
                            search_asset.display_name = self.h.unescape(data['display_name']).encode('utf8')
                            search_asset.task_status = str(data['task_status'])
                            search_asset.asset_type = str(data['asset_type'])
                            search_asset.description = data['description'].encode('utf8')
                            search_asset.episode = data['episode'].encode('utf8')

                            self.row_assets.append(search_asset)
            
            self.reload_tt_spread()
        
    def add_to_shot_btn_callback(self, control, event):
        """Add Selected Asset to Shot List """
        for i in range(len(self.row_assets)):
            row = self.Tactic_Spread.GetRow(i)
            if row.RowSelected:
                self.tt_selected_items.append(row)

        for row in self.tt_selected_items:
            # add sel asset to shot list
            _asset = self.Asset()
            _asset.name = self.count_index(row.Caption)

            self.shot_assets.append(_asset)

        self.reload_shot_spread()


    def load_scene_btn_callback(self, control, event):
        """Get shot Spread List and Load it to Current Scene"""
        Sys = FBSystem()
        app = FBApplication()
        """get all Export Groups in Scene"""
        scene_assets_name = []
        for each in Sys.Scene.Groups:
            if re.search("_Export", each.Name):
                _name = each.Name.replace("_Export", "")
                scene_assets_name.append(_name)
            # elif re.search('SC_', each.Name):
            #     scene_assets_name.append(each.Name)
        
        """get asset file and append to scene"""
        for each in self.shot_assets:
            name = each.name
            # Check if current scene has existed this file
            if name in scene_assets_name:
                continue
            path = str(self.get_asset_file(each))
            if path and (os.path.getsize(path)/1024) > 10:
                options = FBFbxOptions(True, path)

                # options.NamespaceList = each.name
                options.BaseCameras = False
                options.CameraSwitcherSettings = False
                options.CurrentCameraSettings = False
                options.GlobalLightingSettings = False
                options.TransportSettings = False

                ### Dont import take
                if not re.search('VTL_', name, re.I):               ### 排除VFXTool，因为VTXTool在静态模型需要关键帧
                    for index in range(options.GetTakeCount()):
                        options.SetTakeSelect(index, False)
                app.FileAppend(path, False, options)
            else:
                mes = "找不到文件路径 %s \n仍要继续吗？" % (each.name)
                box = FBMessageBox("WARNING", mes, "Yes", "No")
                if box == 1:
                    continue
                elif box == 2:
                    return

            """Replace Components Namespace"""
            for each in Sys.Scene.Components:
                if each.LongName.find(':') != -1:
                    lNamespace = each.LongName.split(':')
                    lNewNamespace = lNamespace[0]
                    if re.search(r"(.*) \d+", each.LongName):
                        new = None
                        if re.search("_Ctrl", ':'.join(lNamespace[:-1])):
                            old = ':'.join(lNamespace[:-1])
                            result = re.search(r'(.*)(_\d+)', name)
                            if result:
                                _t_name = result.group(1)
                                if re.search(_t_name, lNewNamespace):
                                    new = result.group(1) + "_Ctrl" + result.group(2)
                            else:
                                if re.search(name, lNewNamespace):
                                    new = name + "_Ctrl"
                            if new:
                                each.ProcessNamespaceHierarchy(FBNamespaceAction.kFBReplaceNamespace, old, new, False)
                            continue
                        else:
                            result = re.search(r'(.*)(_\d+)', name)
                            if result:
                                _t_name = result.group(1)
                                if re.search(_t_name, lNewNamespace):
                                    new = name
                            else:
                                if re.search(name, lNewNamespace):
                                    new = name
                            if new:
                                if each.ClassName() == "FBCharacter":
                                    each.LongName = new
                                    continue
                                each.ProcessNamespaceHierarchy(FBNamespaceAction.kFBReplaceNamespace, ':'.join(lNamespace[:-1]), new, False)

            """Replace Groups Namespace"""
            for each in Sys.Scene.Groups:
                if re.search(r"(.*) \d+", each.LongName):
                    lNamespace = each.LongName.split(' ')
                    lNewNamespace = lNamespace[0]
                    result = re.search(r'(.*)(_\d+)', name)
                    if result:
                        _t_name = result.group(1)
                        if re.search(_t_name, lNewNamespace):
                            new = lNewNamespace + result.group(2)
                            each.LongName = new
                    else:
                        if re.search(name, lNewNamespace):
                            new = name
                            each.LongName = new
                
        self.shot_selected_items = []
        self.reload_shot_spread()

    def shot_reload_btn_callback(self, control, event):
        """Reload Current Scene Assets"""
        self.shot_assets = []
        self.reload_shot_spread()
        self.update_btm_status()

        for i in range(len(self.shot_assets)):
            row = self.shot_Spread.GetRow(i)
            ass = self.load_asset_status(self.shot_assets[i].name)
            self.update_asset(ass, row)

    def shot_dna_btn_callback(self, control, event):
        selected_items = self.shot_selected_items
        """get all Export Groups in Scene"""
        scene_assets_name = []
        scene_assets= []
        Sys = FBSystem()
        for each in Sys.Scene.Groups:
            if re.search("_Export", each.Name):
                _name = each.Name.replace("_Export", "")
                scene_assets_name.append(_name)
                scene_assets.append(each)

        """whether selected item in Group. If True, reverse status of group"""
        for sel in selected_items:
            sel = re.sub(r'\(\D\)', '', sel.Caption)
            for name in scene_assets_name:
                if name == sel:
                    current_asset = scene_assets[scene_assets_name.index(sel)]
                    current_asset.Show = not(current_asset.Show)
                    current_asset.Pickable = not(current_asset.Pickable)
                    current_asset.Transformable = not(current_asset.Transformable)

        self.reload_shot_spread()
        self.shot_selected_items = []

    def shot_del_btn_callback(self, control, event):
        Sys = FBSystem()
        """get selected items. If its in asset then delete it in list"""
        selected_items = self.shot_selected_items
        for sel in selected_items:
            cap = sel.Caption
            cap = re.sub(r'\(\D\)', '', cap)
            if not self.check_name(cap):
                for each in self.shot_assets:
                    if cap == each.name:
                        print (type(each.name))
                        print ("Delete Asset", each.name)
                        self.shot_assets.remove(each)

                self.shot_Spread.GetRow(sel.Row)
                sel.Remove()

                ### Select Groups Root of selected item
                for each in Sys.Scene.Groups:
                    if re.search("_Export", each.Name):
                        _name = each.Name.replace("_Export", "")
                        if _name == cap:
                            for p in each.Parents:
                                if p.Name != "Scene":
                                    p.Selected = True
                                    for item in p.Items:
                                        item.Selected = True
                                        for comp in item.Components:
                                            comp.Selected = True
                                else:
                                    each.Selected = True
                                    for item in each.Items:
                                        item.Selected = True
                                        for comp in item.Components:
                                            comp.Selected = True
                
                ### Select Ctrl Root Reference
                for each in Sys.Scene.Components:
                    _check_name = each.LongName.split(':')[0]
                    if re.search("_Ctrl", _check_name):
                        _name =_check_name.replace("_Ctrl", "")
                        if _name == cap:
                            for p in each.Parents:
                                if p.Name != "Scene":
                                    p.Selected = True
                                    for comp in p.Components:
                                        comp.Selected = True
                                else:
                                    each.Selected = True
                                    for comp in each.Components:
                                        comp.Selected = True

                self.DeleteObjs()
        self.shot_selected_items = []
        # self.reload_shot_spread()

    def shot_upd_btn_callback(self, control, event):
        app = FBApplication()
        Sys = FBSystem()
        if len(self.shot_selected_items) == 0:
            mes = "请 选 择 物 体 再 更 新"
            FBMessageBox ("   ", mes, "OK", None, None)
            return
        """send order to websocket to get asset status"""
        for each in self.shot_selected_items:
            _name = re.sub(r'\(\D\)', '', each.Caption)
            for ass in self.shot_assets:
                if _name == ass.name:
                    print ("update :",_name)
                    # get latest asset and merge to current scene
                    file_path = self.get_asset_file(ass)
                    if file_path:
                        options = FBFbxOptions(True, str(file_path))
                        self.set_FbxOption_settings(options)
                        app.FileAppend(str(file_path), False, options)
                    
                    # update asset status
                    ass = self.load_asset_status(ass.name)
                    self.update_asset(ass, each)
                    


    def shot_upda_btn_callback(self, control, event):
        app = FBApplication()
        """send order to websocket to get all asset status"""
        for i in range(len(self.shot_assets)):
            
            # get latest asset and merge to current scene
            file_path = self.get_asset_file(self.shot_assets[i])
            if file_path:
                options = FBFbxOptions(True, str(file_path))
                self.set_FbxOption_settings(options)
                app.FileAppend(str(file_path), False, options)

            # update asset status
            row = self.shot_Spread.GetRow(i)
            ass = self.load_asset_status(self.shot_assets[i].name)
            self.update_asset(ass, row)


    def upload_btn_callback(self, control, event):
        """upload current shot asset to tactic"""
        check = True

        asset_list = []
        ban_list = []
        i=0
        for each in self.shot_assets:
            row = self.shot_Spread.GetRow(i)
            i+=1
            if re.search(r'\(D\)', row.Caption):
                ban_list.append(each.name)
                continue
            if self.check_asset_in_Scene(each.name):
                _name = re.sub(r"_\d+", "", each.name)
                asset_list.append(_name)
            else:
                ban_list.append(each.name)

        """If no SC Object in Scene Add a Blank to asset list"""
        sc_in = False
        for name in asset_list:
            if re.search('SC_', name):
                sc_in = True
        if not sc_in:
            asset_list.append('SC_Blank_Scene')
            mes = '当 前 没 有 场 景 已 添 加 空 白 场 景 到 link asset\n'
            box = FBMessageBox( "WARNING MESSAGE", mes, "Ok")


        if len(ban_list) > 0:
            mes = '有 些 物 体 并 不 在 场 景 中:\n' +\
                  '\n'.join(ban_list) + '\n' +\
                  '你 还 需 要 继 续 link 其 他 的 物 体 吗？'
            box = FBMessageBox( "WARNING MESSAGE", mes, "YES", "NO")
            if box == 2:
                check = False

        if not re.search('_Anim', self.shot_name, re.I):
            mes = '当 前 场 景 并 非 镜 头 场 景\n'
            box = FBMessageBox( "WARNING MESSAGE", mes, "Ok")
            return

        if self.current_project == 'select project':
            mes = "没 有 选 择 项 目"
            FBMessageBox ("   ", mes, "OK", None, None)
            self.loadTTProjects()
            return

        start = FBSystem().CurrentTake.LocalTimeSpan.GetStart().GetFrame()
        end = FBSystem().CurrentTake.LocalTimeSpan.GetStop().GetFrame()
        fps = FBPlayerControl().GetTransportFpsValue()

        frame_range = [start, end]
        if not self.TimeCheckBox.State:
            frame_range = []

        # set up sending message
        dic = {}
        dic['type'] = 'mobu'
        dic['opcode'] = 'update_asset'
        dic['project'] = self.current_project
        dic['shot'] = self.shot_name.replace('_Anim', '')
        dic['assets'] = asset_list
        dic['fps'] = fps
        dic['frame_range'] = frame_range
        print (dic)

        if check and len(asset_list)> 0 :
            print (str(dic))
            try:
                self.ws.send(str(dic))
                print("Sent")
                print("Receiving...")
                result = self.ws.recv()
                print("Received '%s'" % result)
            except:
                result = None
            
            if result == None:
                mes = '上传信息错误'
                box = FBMessageBox( "Message", mes, "Ok")
                return


            mes = 'link asset 已 完 成\n'
            box = FBMessageBox( "Message", mes, "Ok")

    def login_btn_callback(self, control, event):
        
        self.user = self.username_text.Text
        if self.password_text.Text.find('***') == -1:
            self.password = self.password_text.Text

        # set up sending message
        dic = {}
        dic['type'] = 'mobu'
        dic['opcode'] = 'login'
        dic['user'] = self.user
        dic['password'] = self.password

        self.ws.send(str(dic))
        print("Sent")
        print("Receiving...")
        result = self.ws.recv()
        print("Received '%s'" % result)

        self.read_write_login_file(2)

        CloseTool(self.login_tool)
        
        self.CreateShotTool()


    def OnShotSpreadEvent(self, control, event):
        pass

    def OnShotRawClickEvent(self, control, event):
        row = self.shot_Spread.GetRow(event.Row)
        cap = row.Caption
        if row.RowSelected:
            if row not in self.shot_selected_items:
                self.shot_selected_items.append(row)
        else:
            c = row.Caption
            for each in self.shot_selected_items:
                if c == each.Caption:
                    self.shot_selected_items.remove(each)

    def OnShotColumnClickEvent(self, control, event):
        pass

    def OnTTSpreadEvent(self, control, event):
        pass
        # print ("Type:%s, Action %d, Row:%d" % (event.Type, event.Action, event.Row))

    def OnTTRawClickEvent(self, control, event):
        pass
        # row = self.Tactic_Spread.GetRow(event.Row)
        # cap = row.Caption
        # if row.RowSelected:
        #     if row not in self.tt_selected_items:
        #         self.tt_selected_items.append(row)
        # else:
        #     c = row.Caption
        #     for each in self.tt_selected_items:
        #         if c == each.Caption:
        #             self.tt_selected_items.remove(each)


    def OnTTColumnClickEvent(self, control, event):
        pass

    def OnProjectChangeEvent(self, control, event):
        """Sets the project selected"""
        self.current_project = control.Items[control.ItemIndex]
        # print ('current project', self.current_project)


    def PopulateLayout_Tree_Tactic(self):

        name = "load_TacticTreeField"
        self.load_TacticTreeField = FBTree()
        self.load_TacticTreeField.CheckBoxes = False
        self.load_TacticTreeField.AutoExpandOnDblClick = True
        self.load_TacticTreeField.AutoExpandOnDragOver = True
        self.load_TacticTreeField.AutoScroll = True
        self.load_TacticTreeField.AutoScrollOnExpand = True
        self.load_TacticTreeField.ItemHeight = 40
        self.load_TacticTreeField.DeselectOnCollapse = True
        self.load_TacticTreeField.EditNodeOn2Select = False
        self.load_TacticTreeField.HighlightOnRightClick = True
        self.load_TacticTreeField.MultiDrag = True
        self.load_TacticTreeField.MultiSelect = False
        self.load_TacticTreeField.NoSelectOnDrag = True
        self.load_TacticTreeField.NoSelectOnRightClick = False
        self.load_TacticTreeField.ShowLines = True


        self.load_TacticTreeField.OnSelect.Add(self.TreeSelectCallback)
        self.load_TacticTreeField.OnClickCheck.Add(self.TreeCheckCallback)

    def PopulateLayout_Tree_Shot(self):

        name = "load_ShotTreeField"
        self.load_ShotTreeField = FBTree()
        self.load_ShotTreeField.CheckBoxes = False
        self.load_ShotTreeField.AutoExpandOnDblClick = True
        self.load_ShotTreeField.AutoExpandOnDragOver = True
        self.load_ShotTreeField.AutoScroll = True
        self.load_ShotTreeField.AutoScrollOnExpand = True
        self.load_ShotTreeField.ItemHeight = 40
        self.load_ShotTreeField.DeselectOnCollapse = True
        self.load_ShotTreeField.EditNodeOn2Select = True
        self.load_ShotTreeField.HighlightOnRightClick = True
        self.load_ShotTreeField.MultiDrag = True
        self.load_ShotTreeField.MultiSelect = True
        self.load_ShotTreeField.NoSelectOnDrag = True
        self.load_ShotTreeField.NoSelectOnRightClick = False
        self.load_ShotTreeField.ShowLines = True

        r = self.load_ShotTreeField.GetRoot()
        n = self.load_ShotTreeField.InsertLast(r, "1")
        n.Checked = False
        n = self.load_ShotTreeField.InsertLast(n, "2")
        for i in range(20):
            self.load_ShotTreeField.InsertLast(n, str(i))
        # n = self.load_ShotTreeField.InsertLast(n, "3")
        # n = self.load_ShotTreeField.InsertLast(n, "4")
        n.Checked = False
        n = self.load_ShotTreeField.InsertLast(r, "5")
        n = self.load_ShotTreeField.InsertLast(n, "6")
        self.load_ShotTreeField.InsertLast(n, "7")

        self.load_ShotTreeField.OnSelect.Add(self.TreeSelectCallback)
        self.load_ShotTreeField.OnClickCheck.Add(self.TreeCheckCallback)


        # mainLyt.AddRegion (name, name, x, y, w, h)
        # mainLyt.SetControl (name, self.load_ShotTreeField)


    def PopulateLayout(self, mainLyt):

        '''*************#
        # Create Layout #
        #*************'''
        x = FBAddRegionParam(0, FBAttachType.kFBAttachLeft, "")
        y = FBAddRegionParam(0, FBAttachType.kFBAttachTop, "")
        w = FBAddRegionParam(0, FBAttachType.kFBAttachRight, "")
        h = FBAddRegionParam(0, FBAttachType.kFBAttachBottom, "")

        main_columns = FBVBoxLayout()
        mainLyt.AddRegion("main", "main", x, y, w, h)
        mainLyt.SetControl("main", main_columns)

        up_column = FBHBoxLayout(FBAttachType.kFBAttachLeft)
        main_columns.AddRelative(up_column, 1200)

        # First, add the left panel.
        column = FBVBoxLayout()
        up_column.AddRelative(column)
        # Add a heading for animation layers.
        heading_row = FBHBoxLayout(FBAttachType.kFBAttachLeft)
        heading_row.AddRelative(None)
        label = FBLabel()
        label.Caption = "Asset in Tactic"
        label.Justify = FBTextJustify.kFBTextJustifyLeft
        label.Style = FBTextStyle.kFBTextStyleBold
        heading_row.Add(label, 120)
        heading_row.AddRelative(None)
        column.AddRelative(heading_row, 0.1)

        # Create a top
        top_row = FBHBoxLayout(FBAttachType.kFBAttachLeft)
        label = FBLabel()
        label.Caption = "Server Asset Browser"
        label.Justify = FBTextJustify.kFBTextJustifyLeft
        label.Style = FBTextStyle.kFBTextStyleNone
        top_row.Add(label, 130)
        top_row.AddRelative(None)

        # Asset for User to Search
        self.Search_word = FBEdit()
        # self.Search_word = search_edit.Text
        # top_row.Add(search_edit, 200)
        top_row.AddRelative(self.Search_word, 70)
        #Add a Search Button
        btn = FBButton()
        btn.Caption = "Search"
        btn.OnClick.Add(self.search_btn_callback)
        top_row.Add(btn, 70)
        top_row.AddRelative(None)
        column.AddRelative(top_row, 0.1)

        # Create a Middel list row1
        list_row = FBHBoxLayout(FBAttachType.kFBAttachLeft)
        column.AddRelative(list_row)

        #Adding Tactic Task Asset View
        self.PopulateLayout_Tree_Tactic()
        self.reload_tactic_tree()
        list_row.Add(self.load_TacticTreeField, 142)

        #Adding List of Asset Folder's Eleme
        list_lyt = FBVBoxLayout()

        self.Tactic_Spread = FBSpread()
        self.Tactic_Spread.Caption = "Name"
        self.Tactic_Spread.MultiSelect = True

        self.reload_tt_spread()

        self.Tactic_Spread.OnCellChange.Add(self.OnTTSpreadEvent)
        self.Tactic_Spread.OnRowClick.Add(self.OnTTRawClickEvent)
        self.Tactic_Spread.OnColumnClick.Add(self.OnTTColumnClickEvent)

        list_lyt.AddRelative(self.Tactic_Spread, 100)
        list_row.AddRelative(list_lyt, 1)

        # Create a bottom button row1.
        buttons_row = FBHBoxLayout(FBAttachType.kFBAttachLeft)
        column.AddRelative(buttons_row, 0.1)

        #Add drop down List of project
        self.project_list = FBList()
        self.project_list.Style = FBListStyle.kFBDropDownList
        self.project_list.Hint = "在此选择工程项目"
        self.reload_project_list()
        # Select the default container.
        self.project_list.OnChange.Add(self.OnProjectChangeEvent)
        buttons_row.Add(self.project_list, 120)

        btn = FBButton()
        btn.Caption = "Load TT Assets"
        btn.Hint = "加载TT资产"
        btn.OnClick.Add(self.reload_tt_assets)
        buttons_row.AddRelative(btn, 100)

        # Secondly, add the middle panel.
        column = FBVBoxLayout()
        column.AddRelative(None)
        btn = FBButton()
        btn.Caption = "Add to Shot>>"
        btn.Hint = "将TT上的资产添加到Shot Asset List列表中"
        btn.OnClick.Add(self.add_to_shot_btn_callback)
        column.Add(btn, 60)
        btn = FBButton()
        btn.Caption = "Load Asset to Scene"
        btn.Hint = "将Shot Asset List列表中的资产加载到场景中"
        btn.OnClick.Add(self.load_scene_btn_callback)
        column.Add(btn, 60)
        column.AddRelative(None)
        up_column.Add(column, 130)

        # Thirdly, add the right panel.
        column = FBVBoxLayout()
        up_column.AddRelative(column)
        # Add a heading for takes.
        heading_row = FBHBoxLayout(FBAttachType.kFBAttachLeft)
        heading_row.AddRelative(None)
        label = FBLabel()
        label.Caption = "Shot Assets"
        label.Justify = FBTextJustify.kFBTextJustifyLeft
        label.Style = FBTextStyle.kFBTextStyleBold
        heading_row.Add(label, 90)
        heading_row.AddRelative(None)
        column.AddRelative(heading_row, 0.05)

        # Create a top
        top_row = FBHBoxLayout(FBAttachType.kFBAttachLeft)
        label = FBLabel()
        label.Caption = "Shot Asset List"
        label.Justify = FBTextJustify.kFBTextJustifyLeft
        label.Style = FBTextStyle.kFBTextStyleNone
        top_row.Add(label, 260)
        # top_row.AddRelative(None)
        # Add a Search Button
        btn = FBButton()
        btn.Caption = "Upload Asset List to TT"
        btn.Hint = "将Shot Asset List列表中(E)的资产更新到TT上"
        btn.OnClick.Add(self.upload_btn_callback)
        top_row.Add(btn, 150)
        # Add a time check box
        self.TimeCheckBox = FBButton()
        self.TimeCheckBox.Caption = "Upload Frame"
        self.TimeCheckBox.Style = FBButtonStyle.kFBCheckbox
        self.TimeCheckBox.State = True
        top_row.Add(self.TimeCheckBox, 100)
        # top_row.AddRelative(btn, 1)
        column.AddRelative(top_row, 0.1)

        # Add shot Asset Tree
        # self.PopulateLayout_Tree_Shot()
        # column.AddRelative(self.load_ShotTreeField)
        list_row = FBHBoxLayout(FBAttachType.kFBAttachLeft)
        column.AddRelative(list_row, 0.7)
        list_lyt = FBVBoxLayout()
        self.shot_Spread = FBSpread()
        self.shot_Spread.Caption = "Name"
        self.shot_Spread.MultiSelect = True

        self.reload_shot_spread()

        self.shot_Spread.OnCellChange.Add(self.OnShotSpreadEvent)
        self.shot_Spread.OnRowClick.Add(self.OnShotRawClickEvent)
        self.shot_Spread.OnColumnClick.Add(self.OnShotColumnClickEvent)

        list_lyt.AddRelative(self.shot_Spread, 320)
        list_row.AddRelative(list_lyt, 0.1)

        # Create a bottom button row.
        buttons_row = FBHBoxLayout(FBAttachType.kFBAttachLeft)
        column.AddRelative(buttons_row, 0.1)

        btn_callbacks = (("ReLoad", "重新加载场景中的物体", self.shot_reload_btn_callback),
                        ("Disable/Enable", "Show/Hide选中的物体", self.shot_dna_btn_callback),
                        ("Delete", "删除选中的物体", self.shot_del_btn_callback),
                        ("Update", "更新选中的物体", self.shot_upd_btn_callback),
                        ("Update All", "更新Show Asset List中所有的物体", self.shot_upda_btn_callback),
                        )
        ratio = 1.0 / len(btn_callbacks)
        for label, hint, func in btn_callbacks:
            btn = FBButton()
            btn.Caption = label
            btn.Hint = hint
            btn.OnClick.Add(func)
            buttons_row.AddRelative(btn, ratio)

        low_column = FBHBoxLayout(FBAttachType.kFBAttachLeft)
        main_columns.AddRelative(low_column,80)

        # Lastly, add the Bottom panel.
        column = FBVBoxLayout()
        low_column.AddRelative(column)
        # Add a heading of bottom status
        heading_row = FBHBoxLayout(FBAttachType.kFBAttachLeft)
        heading_row.AddRelative(None)
        self.btm_status_label = FBLabel()

        self.update_btm_status()

        self.btm_status_label.Justify = FBTextJustify.kFBTextJustifyCenter
        self.btm_status_label.Style = FBTextStyle.kFBTextStyleBold
        heading_row.Add(self.btm_status_label, 1000)
        heading_row.AddRelative(None)
        column.AddRelative(heading_row, 10)


    def CreateTool(self):
        # Tool creation will serve as the hub for all other controls
        t = FBCreateUniqueTool("MB Shot Assiatant")
        self.PopulateLayout(t)
        # Button creation
        t.StartSizeX = 1200
        t.StartSizeY = 480
        ShowTool(t)

    def LoginPopulateLayout(self, mainLyt):

        '''*************#
        # Create Layout #
        #*************'''
        x = FBAddRegionParam(0, FBAttachType.kFBAttachLeft, "")
        y = FBAddRegionParam(0, FBAttachType.kFBAttachTop, "")
        w = FBAddRegionParam(0, FBAttachType.kFBAttachRight, "")
        h = FBAddRegionParam(0, FBAttachType.kFBAttachBottom, "")

        main_columns = FBVBoxLayout()
        mainLyt.AddRegion("main", "main", x, y, w, h)
        mainLyt.SetControl("main", main_columns)
            
        column = FBVBoxLayout()
        # Create a top
        top_row = FBHBoxLayout(FBAttachType.kFBAttachLeft)
        label = FBLabel()
        label.Caption = "Tactic 用 户 名："
        label.Justify = FBTextJustify.kFBTextJustifyLeft
        label.Style = FBTextStyle.kFBTextStyleNone
        top_row.Add(label, 95)
        top_row.AddRelative(None)

        self.username_text = FBEdit()
        self.username_text.Text = str(self.user)
        top_row.AddRelative(self.username_text, 30)
        top_row.AddRelative(None)
        column.AddRelative(top_row, 0.08)

        # Create Second
        second_row = FBHBoxLayout(FBAttachType.kFBAttachLeft)
        label = FBLabel()
        label.Caption = "Tactic 密 码："
        label.Justify = FBTextJustify.kFBTextJustifyLeft
        label.Style = FBTextStyle.kFBTextStyleNone
        second_row.Add(label, 95)
        second_row.AddRelative(None)

        self.password_text = FBEdit()
        # top_row.Add(search_edit, 200)
        self.password_text.Text = "*"*len(self.password)
        second_row.AddRelative(self.password_text, 30)
        second_row.AddRelative(None)
        column.AddRelative(second_row, 0.08)

        third_row = FBHBoxLayout(FBAttachType.kFBAttachLeft)
        label = FBLabel()
        label.Caption = ""
        label.Justify = FBTextJustify.kFBTextJustifyLeft
        label.Style = FBTextStyle.kFBTextStyleNone
        third_row.Add(label, 80)
        #Add a Search Button
        btn = FBButton()
        btn.Caption = "确认"
        btn.OnClick.Add(self.login_btn_callback)
        third_row.Add(btn, 120)
        third_row.AddRelative(None)
        column.AddRelative(third_row, 0.1)
        
        main_columns.AddRelative(column, 10)

    def CreateLoginTool(self):
        # Check if it has Login File 
        self.read_write_login_file(1)

        # Tool creation will serve as the hub for all other controls
        self.login_tool = FBCreateUniqueTool("Login")
        self.LoginPopulateLayout(self.login_tool)
        # Button creation
        self.login_tool.StartSizeX = 300
        self.login_tool.StartSizeY = 150
        ShowTool(self.login_tool)

    def main(self):
        """Create web socket """
        try:
            setdefaulttimeout(1200)
            self.ws = create_connection("ws://localhost:4200")
        except:
            mes = '请 打 开 Socket Handler\n'
            box = FBMessageBox( "Message", mes, "Ok")
            return

        # # 0-Login Mb accont
        # self.CreateLoginTool()
        
        self.CreateShotTool()

    def CreateShotTool(self):
        # 1-Load All Project List Before Laod Window
        self.loadTTProjects()
        # 2-Show Tool When WebSocket Connected
        self.CreateTool()


shot_assistant = MB_Shot_Assistant()
shot_assistant.main()